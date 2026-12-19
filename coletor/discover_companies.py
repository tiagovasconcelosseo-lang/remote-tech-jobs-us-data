#!/usr/bin/env python3
"""Descobre/verifica empresas p/ companies.json (sem IA/token, so APIs publicas).

Fonte de candidatas: lista aberta CC BY 4.0 de boards Greenhouse/Ashby/Lever
(github.com/dougal-paw/ats-job-boards, boards.csv). Cada slug candidata e
testada DE VERDADE na API publica do ATS e so entra se responder com pelo
menos 1 vaga tech remota elegivel EUA com ate 60 dias (mesmo filtro do
collect.py). Ranking: marcas conhecidas primeiro, depois nº de vagas que
passam no filtro. Uso: python3 coletor/discover_companies.py [--test 1600] [--target 500]
"""
import argparse, csv, io, json, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect import keep, UA  # mesmo filtro tech+remoto+EUA do coletor

ROOT = Path(__file__).resolve().parent.parent
BOARDS_URL = "https://raw.githubusercontent.com/dougal-paw/ats-job-boards/main/boards.csv"
MAX_AGE_DAYS = 60
# boards que nao sao empregador direto tech (agregador, pesquisa, agencia, clinica de provedores)
JUNK = re.compile(r"survey|jobgether|staffing|recruiting|talent[- ]?solutions|coaches|"
                  r"clinical|provider network|hospitality|field sales|retail", re.I)
KNOWN_FIX = {"openai": "OpenAI", "posthog": "PostHog", "gitlab": "GitLab", "github": "GitHub",
             "mongodb": "MongoDB", "cultureamp": "Culture Amp", "grafanalabs": "Grafana Labs",
             "clickhouse": "ClickHouse", "tailscale": "Tailscale", "datadog": "Datadog"}

KNOWN_FIX.update({"rubrik": "Rubrik", "destinationknot": "Destination Knot",
                  "gohighlevel": "GoHighLevel", "hhaexchange": "HHAeXchange",
                  "merklescience": "Merkle Science", "pditechnologies": "PDI Technologies",
                  "planettechnologies": "Planet Technologies", "pointclickcare": "PointClickCare",
                  "smiledigitalhealth": "Smile Digital Health", "teamsnap": "TeamSnap",
                  "truezerotech": "True Zero Tech", "tryjeeves": "Jeeves",
                  "wadetrim": "Wade Trim", "weloglobal": "Welo Global",
                  "crosscountry-consulting": "CrossCountry Consulting", "brillio-2": "Brillio"})

def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def fresh(posted):
    try:
        d = datetime.fromisoformat(str(posted)[:10]).date()
    except Exception:
        return False
    return d >= (datetime.now(timezone.utc).date() - timedelta(days=MAX_AGE_DAYS))


def test_board(row):
    """Retorna (row, vagas_que_passam, total_abertas) ou (row, -1, erro)."""
    ats, slug = row["ats"], row["slug"]
    try:
        if ats == "greenhouse":
            jobs = fetch_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs").get("jobs", [])
            ok = [j for j in jobs if keep(j["title"], (j.get("location") or {}).get("name", ""))
                  and fresh(j.get("updated_at", ""))]
        elif ats == "ashby":
            jobs = fetch_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}").get("jobs", [])
            ok = []
            for j in jobs:
                if not j.get("isListed", True):
                    continue
                country = (((j.get("address") or {}).get("postalAddress") or {})
                           .get("addressCountry", "") or "")
                if country and country.upper() not in ("US", "USA", "UNITED STATES"):
                    continue
                if keep(j["title"], f"{j.get('location','')} {country}", j.get("workplaceType", "") or "") \
                        and fresh(j.get("publishedAt", "")):
                    ok.append(j)
        elif ats == "lever":
            jobs = fetch_json(f"https://api.lever.co/v0/postings/{slug}?mode=json&limit=250")
            ok = []
            for j in jobs:
                c = j.get("categories") or {}
                country = j.get("country", "") or ""
                if country and country.upper() not in ("US", "USA"):
                    continue
                posted = (datetime.fromtimestamp(j["createdAt"] / 1000, timezone.utc).date().isoformat()
                          if j.get("createdAt") else "")
                if keep(j["text"], f"{c.get('location','')} {country}", j.get("workplaceType", "") or "") \
                        and fresh(posted):
                    ok.append(j)
        else:
            return row, -1, "ats nao suportado"
        return row, len(ok), len(jobs)
    except Exception as e:
        return row, -1, str(e)[:60]


def pretty_name(row):
    if row["slug"] in KNOWN_FIX:
        return KNOWN_FIX[row["slug"]]
    name = (row.get("company_name") or "").strip()
    if name:
        return re.sub(r",?\s+(Inc\.?|LLC|Ltd\.?|Corp\.?)$", "", name).strip()
    slug = row["slug"]
    if slug in KNOWN_FIX:
        return KNOWN_FIX[slug]
    return " ".join(w.capitalize() for w in re.split(r"[-_]", slug) if w)


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", type=int, default=1600, help="candidatas a testar na API")
    ap.add_argument("--target", type=int, default=500, help="empresas finais em companies.json")
    args = ap.parse_args()
    t0 = time.time()

    req = urllib.request.Request(BOARDS_URL, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = list(csv.DictReader(io.StringIO(r.read().decode("utf-8", "replace"))))
    for r in rows:
        for k in ("open_jobs", "remote_jobs", "jobs_with_pay_range"):
            r[k] = int(r[k] or 0)
    pool = [r for r in rows if r["ats"] in ("greenhouse", "ashby", "lever")
            and r["remote_jobs"] >= 4 and r["open_jobs"] <= 2500
            and not JUNK.search(f"{r['slug']} {r['company_name']} {r['top_department']}")]
    pool.sort(key=lambda r: -r["remote_jobs"])
    pool = pool[:args.test]
    # marcas ja conhecidas entram no teste mesmo fora do corte
    known = {(c["ats"], c["slug"]) for c in
             json.loads((ROOT / "coletor/companies-candidates.json").read_text())}
    have = {(r["ats"], r["slug"]) for r in pool}
    by_key = {(r["ats"], r["slug"]): r for r in rows}
    for k in known - have:
        if k in by_key:
            pool.append(by_key[k])
        else:  # slug conhecido fora da lista aberta: testa direto
            pool.append(dict(ats=k[0], slug=k[1], company_name="", open_jobs=0,
                             remote_jobs=0, jobs_with_pay_range=0, top_department=""))
    print(f"candidatas a testar: {len(pool)} (lista aberta: {len(rows)} boards)")

    results = []
    with ThreadPoolExecutor(max_workers=12) as ex:
        for row, ok, total in ex.map(test_board, pool):
            results.append((row, ok, total))
    responded = [(r, ok, t) for r, ok, t in results if ok >= 0]
    qualified = [(r, ok, t) for r, ok, t in results if ok >= 1]
    print(f"responderam na API: {len(responded)}/{len(pool)} | "
          f"com >=1 vaga tech remota EUA <=60d: {len(qualified)} | {time.time()-t0:.0f}s")

    # dedupe mesma empresa em mais de um ATS: fica a de mais vagas que passam
    best = {}
    for r, ok, t in qualified:
        key = norm(pretty_name(r)) or norm(r["slug"])
        if key not in best or ok > best[key][1]:
            best[key] = (r, ok, t)
    ranked = sorted(best.values(),
                    key=lambda x: ((x[0]["ats"], x[0]["slug"]) not in known, -x[1]))
    print(f"empresas unicas qualificadas: {len(ranked)}")

    chosen = ranked[:args.target]
    companies = [dict(ats=r["ats"], slug=r["slug"], name=KNOWN_FIX.get(r["slug"], pretty_name(r)))
                 for r, ok, t in chosen]
    companies.sort(key=lambda c: c["name"].lower())
    (ROOT / "coletor/companies.json").write_text(json.dumps(companies, indent=1, ensure_ascii=False))
    pool_out = [dict(ats=r["ats"], slug=r["slug"], name=pretty_name(r),
                     qualifying_jobs=ok, open_jobs=t) for r, ok, t in ranked]
    (ROOT / "coletor/companies-verified-pool.json").write_text(
        json.dumps(dict(verified_at=datetime.now(timezone.utc).isoformat(),
                        source="boards.csv CC BY 4.0 + teste direto nas APIs publicas",
                        companies=pool_out), indent=1, ensure_ascii=False))
    from collections import Counter
    print("companies.json:", len(companies), Counter(c["ats"] for c in companies),
          "| vagas qualificadas somadas (teste):", sum(ok for _, ok, _ in chosen))


if __name__ == "__main__":
    main()
