#!/usr/bin/env python3
"""Coletor de vagas remotas tech EUA direto das empresas (Lever/Greenhouse/Ashby).
Sem IA, sem token, sem chave. Roda a cada 10-15 min (cron/GitHub Actions),
detecta vaga nova comparando com a coleta anterior e gera jobs.json + new.json.
Regra dos 60 dias (pedido do Tiago): vaga com mais de 60 dias sai da lista
automaticamente, alem de sair quando a empresa fecha a vaga. A data usada e a
publicada pelo ATS (Lever createdAt, Ashby publishedAt; Greenhouse so expoe
updated_at, entao vale a ultima atualizacao da vaga).
"""
import html, json, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

MAX_AGE_DAYS = 60  # vaga mais velha que isso sai da lista
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPANIES = json.loads((ROOT/"coletor/companies.json").read_text())
UA = {"User-Agent":"RemoteTechJobsUS/1.0 (job aggregator; contact tiago.celos@icloud.com)"}

TECH = re.compile(r"engineer|developer|software|backend|back-end|frontend|front-end|full.?stack|devops|sre|platform|data|machine learning|\bml\b|\bai\b|ios|android|mobile|security|qa|quality|product manager|product designer|ux|ui designer|infrastructure|cloud|architect|technical|analytics|scientist", re.I)
NONTECH = re.compile(r"sales|account executive|recruiter|marketing|legal|counsel|finance|accounting|operations associate|customer success|customer support|people partner|hr |human resources|office manager|executive assistant|business development|partnerships manager|content|copywriter|brand", re.I)
REMOTE = re.compile(r"remote|work from home|distributed|anywhere", re.I)
US = re.compile(r"united states|\busa\b|\bu\.s\.|remote.?us|us.?remote|north america|americas|worldwide|global|anywhere", re.I)
NONUS_ONLY = re.compile(r"^(?!.*(united states|usa|u\.s\.|north america|americas|worldwide|global|anywhere)).*(canada|europe|emea|apac|latam|latin america|india|brazil|mexico|uk|united kingdom|germany|france|spain|portugal|poland|australia|singapore|japan|korea|israel|ireland|netherlands|sweden|norway|denmark|finland|italy|romania|ukraine|argentina|colombia|chile|peru|philippines|vietnam|indonesia|turkey|egypt|nigeria|kenya|south africa|pakistan|bangladesh|sri lanka|nepal|thailand|malaysia|taiwan|hong kong|new zealand)", re.I)
SKILLS = ["React","TypeScript","JavaScript","Python","Go","Rust","Java","Kotlin","Swift","iOS","Android","Node","AWS","Kubernetes","SQL","Machine Learning","AI","Data","DevOps","Security","Frontend","Backend","Full Stack","Product","Design","QA"]

def fetch(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            wait = min(int(e.headers.get("Retry-After") or 2 ** attempt), 15)
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)

def skills_of(title):
    return [s for s in SKILLS if re.search(r"\b"+re.escape(s)+r"\b", title, re.I)][:4]

def keep(title, location, workplace=""):
    if not TECH.search(title) or NONTECH.search(title): return False
    loc = f"{location} {workplace}"
    if workplace and workplace.lower() not in ("remote",): return False
    if not REMOTE.search(loc): return False
    if NONUS_ONLY.search(loc): return False
    # localização genérica "Remote" de empresa dos EUA: aceita; com país, exige EUA/global
    if re.search(r"[A-Za-z]{3,}", location.replace("Remote","").replace("remote","")) and not US.search(loc):
        # cidade/estado dos EUA sem escrever USA: aceita se tiver estado US
        if not re.search(r",\s*(AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY)\b", location):
            return False
    return True

def money(v):
    return f"${int(v)//1000}k" if v else None

def from_greenhouse(slug, name):
    d = fetch(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true")
    out=[]
    for j in d.get("jobs",[]):
        loc=(j.get("location") or {}).get("name","")
        if not keep(j["title"], loc): continue
        sal=None
        # extrai só a faixa salarial (fato); descrição não é guardada nem copiada
        txt=re.sub(r"<[^>]+>"," ",html.unescape(html.unescape(j.get("content","") or "")))
        m=re.search(r"\$([\d,]{6,})\s*(?:-|–|—|to)\s*\$([\d,]{6,})", txt)
        if m:
            lo,hi=int(m.group(1).replace(",","")),int(m.group(2).replace(",",""))
            if 30000<=lo<hi<=1000000: sal=f"{money(lo)}–{money(hi)}" 
        out.append(dict(id=f"gh-{j['id']}", title=j["title"].strip(), company=name,
            location=loc, salary=sal, skills=skills_of(j["title"]),
            posted=(j.get("updated_at") or "")[:10], apply=j["absolute_url"], source="Greenhouse"))
    return out

def from_lever(slug, name):
    d = fetch(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    out=[]
    for j in d:
        c=j.get("categories") or {}
        loc=c.get("location","") or ""
        wp=j.get("workplaceType","") or ""
        country=j.get("country","") or ""
        if country and country.upper() not in ("US","USA"): continue
        if not keep(j["text"], f"{loc} {country}", wp): continue
        sal=None; s=j.get("salaryRange") or {}
        if s.get("min"): sal=f"{money(s['min'])}–{money(s.get('max'))}"
        out.append(dict(id=f"lv-{j['id']}", title=j["text"].strip(), company=name,
            location=loc or "Remote (US)", salary=sal, skills=skills_of(j["text"]),
            posted=datetime.fromtimestamp(j["createdAt"]/1000, timezone.utc).date().isoformat() if j.get("createdAt") else "",
            apply=j.get("applyUrl") or j.get("hostedUrl"), source="Lever"))
    return out

def from_ashby(slug, name):
    d = fetch(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true")
    out=[]
    for j in d.get("jobs",[]):
        if not j.get("isListed", True): continue
        loc=j.get("location","") or ""
        wp=j.get("workplaceType","") or ""
        addr=((j.get("address") or {}).get("postalAddress") or {})
        country=addr.get("addressCountry","") or ""
        if country and country.upper() not in ("US","USA","UNITED STATES"): continue
        if not keep(j["title"], f"{loc} {country}", wp): continue
        sal=None; comp=j.get("compensation") or {}
        summ=comp.get("compensationTierSummary") or comp.get("scrapeableCompensationSalarySummary")
        if summ: sal=str(summ)[:60]
        out.append(dict(id=f"ab-{j['id']}", title=j["title"].strip(), company=name,
            location=loc or "Remote (US)", salary=sal, skills=skills_of(j["title"]),
            posted=(j.get("publishedAt") or "")[:10], apply=j.get("applyUrl") or j.get("jobUrl"), source="Ashby"))
    return out

FETCH={"greenhouse":from_greenhouse,"lever":from_lever,"ashby":from_ashby}

# Logo oficial: as APIs de vagas nao entregam logo, mas a pagina publica de
# carreiras da empresa (no sistema dela) expoe a logo oficial no og:image /
# org-theme-logo, hospedada no CDN do proprio ATS. Guardamos so a URL
# (hotlink, sem copiar arquivo), com cache de 30 dias e teto por coleta
# para nao pesar a rodada de 10-15 min. Sem logo -> app usa a inicial.
BOARD_URL={"greenhouse":"https://job-boards.greenhouse.io/{slug}",
           "lever":"https://jobs.lever.co/{slug}",
           "ashby":"https://jobs.ashbyhq.com/{slug}"}
LOGO_HOST_OK=("greenhouse.io","lever-client-logos","ashbyhq.com","ashbyprd.com")
LOGO_CACHE=ROOT/"coletor/logos.json"
LOGO_MAX_REFRESH=60

def fetch_logo(c):
    url=BOARD_URL[c["ats"]].format(slug=c["slug"])
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=20) as r:
        page=r.read(400000).decode("utf-8","ignore")
    page=page.replace('\\/','/')
    m=(re.search(r'org-theme-logo/[^"\' ]+',page)
       or re.search(r'property="og:image"\s+content="([^"]+)"',page)
       or re.search(r'content="([^"]+)"\s+property="og:image"',page)
       or re.search(r'name="twitter:image"\s+content="([^"]+)"',page)
       or re.search(r'rel="(?:shortcut )?icon"[^>]*href="([^"]+)"',page))
    if not m: return None
    logo=html.unescape(m.group(1) if m.lastindex else "https://app.ashbyhq.com/api/images/"+m.group(0))
    if not logo.startswith("https://") or not any(h in logo for h in LOGO_HOST_OK):
        return None
    return logo

def refresh_logos(companies):
    cache={}
    if LOGO_CACHE.exists():
        try: cache=json.loads(LOGO_CACHE.read_text())
        except Exception: cache={}
    today=datetime.now(timezone.utc).date()
    stale=[]
    for c in companies:
        e=cache.get(f'{c["ats"]}:{c["slug"]}')
        # sem logo tenta de novo no dia seguinte; com logo, cache de 30 dias
        if not e or (today-datetime.fromisoformat(e["checked"]).date()).days>=(30 if e.get("url") else 1):
            stale.append(c)
    def one(c):
        try: return c,fetch_logo(c)
        except Exception: return c,None
    with ThreadPoolExecutor(max_workers=20) as ex:
        for c,logo in ex.map(one,stale[:LOGO_MAX_REFRESH]):
            cache[f'{c["ats"]}:{c["slug"]}']=dict(url=logo,checked=today.isoformat(),name=c["name"])
    LOGO_CACHE.write_text(json.dumps(cache,indent=0,sort_keys=True))
    return {c["name"]:(cache.get(f'{c["ats"]}:{c["slug"]}') or {}).get("url") for c in companies}


def collect():
    jobs, ok, fail = [], [], []
    def one(c):
        try: return c, FETCH[c["ats"]](c["slug"], c["name"]), None
        except Exception as e: return c, [], str(e)[:80]
    with ThreadPoolExecutor(max_workers=20) as ex:
        for c, js, err in ex.map(one, COMPANIES):
            if err: fail.append((c["name"],err))
            else: ok.append((c["name"],len(js))); jobs += js
    # dedupe (id e titulo+empresa, caso a empresa esteja em 2 ATS) + ordena por data
    seen={}
    for j in jobs: seen[(j["company"].lower(), j["title"].lower())]=j
    jobs=list(seen.values())
    # regra dos 60 dias: mais velha que 60 dias sai; sem data valida tambem sai
    cutoff=(datetime.now(timezone.utc).date()-timedelta(days=MAX_AGE_DAYS)).isoformat()
    fresh=[j for j in jobs if (j["posted"] or "") >= cutoff]
    expired=len(jobs)-len(fresh)
    jobs=sorted(fresh, key=lambda j:j["posted"] or "", reverse=True)
    return jobs, ok, fail, expired

def main():
    t0=time.time()
    jobs, ok, fail, expired = collect()
    prev_path = ROOT/"app/www/jobs.json"
    prev_ids=set()
    if prev_path.exists():
        try: prev_ids={j["id"] for j in json.loads(prev_path.read_text())["jobs"]}
        except Exception: pass
    new=[j for j in jobs if j["id"] not in prev_ids] if prev_ids else []
    now=datetime.now(timezone.utc).isoformat()
    logos={k:v for k,v in refresh_logos(COMPANIES).items() if v and any(j["company"]==k for j in jobs)}
    payload=dict(generated_at=now, total=len(jobs), companies_ok=len(ok), logos=logos,
                 companies_total=len(COMPANIES), new_since_last=len(new),
                 max_age_days=MAX_AGE_DAYS, expired_removed=expired, jobs=jobs)
    prev_path.write_text(json.dumps(payload))
    (ROOT/"app/www/logos.json").write_text(json.dumps(logos,sort_keys=True))
    (ROOT/"coletor/new.json").write_text(json.dumps(dict(generated_at=now,new=new),indent=1))
    hist_path=ROOT/"coletor/history.json"
    hist=json.loads(hist_path.read_text()) if hist_path.exists() else []
    hist.append(dict(at=now,total=len(jobs),new=len(new),expired_removed=expired,
                     companies_ok=len(ok),seconds=round(time.time()-t0,1)))
    hist=hist[-200:]  # historico limitado, arquivo leve
    hist_path.write_text(json.dumps(hist,indent=1))
    print(f"empresas ok {len(ok)}/{len(COMPANIES)} | vagas {len(jobs)} | novas desde ultima coleta {len(new)} | removidas por >60 dias {expired} | {time.time()-t0:.1f}s")
    for n,c in sorted(ok,key=lambda x:-x[1]): print(f"  {n}: {c}")
    if fail: print("falhas:", fail)
    for j in jobs[:12]: print(" -",j["posted"],j["title"],"|",j["company"],"|",j["salary"] or "salario n/i","|",j["apply"])

if __name__=="__main__": main()
