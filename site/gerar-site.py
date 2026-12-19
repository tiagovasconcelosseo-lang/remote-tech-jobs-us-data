#!/usr/bin/env python3
"""Gera site estatico das vagas: designer pro (topo logo/menu, hero, busca, numeros, cartoes logo/salario/Apply, banner app com celular)."""
import json, html, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
APP = "https://apps.apple.com/app/id6849393719"
BASE = "https://tiagovasconcelosseo-lang.github.io/remote-tech-jobs-us-data"
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:80]
CSS = """
*{box-sizing:border-box}body{font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#FAF7F0;color:#141A2E;margin:0}
a{color:inherit}
header{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:1px solid #EDE6D6}
.nav{max-width:1140px;margin:auto;padding:14px 24px;display:flex;align-items:center;gap:28px}
.logo{display:flex;align-items:center;gap:11px;text-decoration:none;font-weight:900;font-size:18px;letter-spacing:-.02em}
.logo .mark{width:40px;height:40px;border-radius:11px;background:linear-gradient(135deg,#0A7A4A,#12B76A);color:#fff;display:flex;align-items:center;justify-content:center;font-size:21px;box-shadow:0 6px 16px rgba(10,122,74,.35)}
.logo small{display:block;font-size:11px;font-weight:700;color:#0A7A4A;letter-spacing:.08em;text-transform:uppercase}
.menu{margin-left:auto;display:flex;align-items:center;gap:26px;font-weight:700;font-size:15px}
.menu a{text-decoration:none;color:#3A4260}.menu a:hover{color:#0A7A4A}
.btn{display:inline-block;background:#0A7A4A;color:#fff!important;text-decoration:none;font-weight:800;padding:11px 20px;border-radius:999px;box-shadow:0 8px 20px rgba(10,122,74,.30)}
main{max-width:1140px;margin:auto;padding:28px 24px 10px}
.hero{background:linear-gradient(135deg,#EAF7EF,#FFF6DE);border:1px solid #E4EAD9;border-radius:28px;padding:52px 44px;text-align:center;box-shadow:0 18px 44px rgba(20,26,46,.07)}
.pill{display:inline-block;background:#fff;border:1px solid #DCE8D8;color:#0A7A4A;font-weight:800;font-size:13px;padding:7px 14px;border-radius:999px}
h1{font-size:56px;line-height:1.04;letter-spacing:-.035em;margin:20px 0 14px}h1 .g{color:#0A7A4A}
.sub{color:#5A627E;font-size:18px;max-width:640px;margin:0 auto}
.search{max-width:680px;margin:30px auto 8px;display:flex;gap:10px;background:#fff;padding:8px;border-radius:999px;border:1px solid #E2E0D2;box-shadow:0 14px 34px rgba(20,26,46,.10)}
.search input{flex:1;border:0;outline:0;font-size:16px;padding:10px 16px;background:transparent;min-width:0}
.stats{display:flex;justify-content:center;gap:54px;flex-wrap:wrap;margin-top:34px}
.stat b{font-size:32px;letter-spacing:-.03em}.stat span{display:block;font-size:11px;font-weight:800;letter-spacing:.09em;color:#8A8FA3;text-transform:uppercase;margin-top:3px}
h2.sec{font-size:28px;letter-spacing:-.02em;margin:40px 0 4px}.muted{color:#6B7280}
#count{color:#0A7A4A;font-weight:800}
.card{background:#fff;border:1px solid #EDE6D6;border-radius:20px;padding:20px 22px;margin:14px 0;display:flex;align-items:center;gap:18px;box-shadow:0 6px 22px rgba(20,26,46,.05);transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-2px);box-shadow:0 14px 34px rgba(20,26,46,.10)}
.avatar{flex:0 0 auto;width:56px;height:56px;border-radius:16px;background:linear-gradient(135deg,#141A2E,#0A7A4A);color:#fff;font-weight:900;font-size:24px;display:flex;align-items:center;justify-content:center}
.card .info{flex:1;min-width:0}.card h3{margin:0 0 4px;font-size:18px;letter-spacing:-.01em}.card h3 a{text-decoration:none}
.sal{flex:0 0 auto;background:#EAF7EF;color:#0A7A4A;font-weight:900;padding:9px 14px;border-radius:999px;font-size:15px;white-space:nowrap}
.apply{flex:0 0 auto;background:#141A2E;color:#fff;text-decoration:none;font-weight:800;padding:12px 22px;border-radius:999px}
.appbanner{margin:52px 0 8px;background:linear-gradient(120deg,#0B1226,#0A4A30);color:#fff;border-radius:30px;padding:48px;display:flex;align-items:center;gap:44px;overflow:hidden;box-shadow:0 26px 60px rgba(11,18,38,.35)}
.appbanner h2{font-size:38px;line-height:1.1;letter-spacing:-.03em;margin:10px 0}
.appbanner p{color:#C9D4E8;font-size:17px;max-width:480px}
.store{display:inline-block;background:#fff;color:#0B1226;text-decoration:none;font-weight:900;padding:15px 26px;border-radius:999px;font-size:16px;margin-top:12px}
.phone{flex:0 0 auto;width:230px;height:460px;background:#0B1226;border:10px solid #222A44;border-radius:42px;padding:20px 16px;transform:rotate(4deg);box-shadow:0 30px 60px rgba(0,0,0,.45)}
.phone .notch{width:84px;height:20px;background:#222A44;border-radius:999px;margin:0 auto 16px}
.phone .pt{font-weight:900;font-size:17px}.phone .ps{color:#8FE3B4;font-size:12px;font-weight:800;margin:4px 0 14px}
.mini{background:#fff;color:#141A2E;border-radius:14px;padding:12px;margin:10px 0;font-size:12px}.mini b{font-size:13px}.mini .ms{color:#0A7A4A;font-weight:900}
footer{text-align:center;color:#8A8FA3;padding:34px 20px 44px;font-size:14px}
@media(max-width:760px){h1{font-size:38px}.menu a:not(.btn){display:none}.hero{padding:36px 22px}.stats{gap:28px}.card{flex-wrap:wrap}.appbanner{flex-direction:column;text-align:center;padding:38px 26px}.appbanner p{margin:auto}.phone{transform:none}}
"""
def page(title, desc, body, url=""):
    canon = f'<link rel="canonical" href="{url}">' if url else ""
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
      f'<meta name="viewport" content="width=device-width,initial-scale=1">'
      f'<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">{canon}'
      f'<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">'
      f'<style>{CSS}</style></head><body>'
      f'<header><div class="nav"><a class="logo" href="{BASE}/"><span class="mark">💼</span><span>Remote Tech Jobs<small>US Salary</small></span></a>'
      f'<nav class="menu"><a href="{BASE}/#jobs">Jobs</a><a href="{BASE}/#app">iOS App</a><a class="btn" href="{APP}">Get the free app</a></nav></div></header>'
      f'<main>{body}</main>'
      f'<footer>Remote Tech Jobs: US Salary · Updated every 10-15 minutes · <a href="{APP}">Get the free iOS app</a></footer>'
      f"<script>var q=document.getElementById('q');if(q){{q.addEventListener('input',function(){{var v=q.value.toLowerCase(),n=0;document.querySelectorAll('.card').forEach(function(c){{var ok=c.textContent.toLowerCase().indexOf(v)>-1;c.style.display=ok?'':'none';if(ok)n++;}});var el=document.getElementById('count');if(el)el.textContent=n;}});}}</script>"
      f'</body></html>')
def main(out):
    data = json.loads((ROOT / "app/www/jobs.json").read_text())
    jobs = data.get("jobs", data) if isinstance(data, dict) else data
    out = Path(out); (out / "jobs").mkdir(parents=True, exist_ok=True)
    cards = ""; urls = [BASE + "/"]
    for j in jobs[:500]:
        t = j.get("title", ""); c = j.get("company", "")
        sal = j.get("salary") or j.get("salary_text") or ""
        s = slug(t + "-" + c); url = f"{BASE}/jobs/{s}.html"; urls.append(url)
        initial = html.escape((c.strip()[:1] or "R").upper())
        cards += (f'<article class="card"><div class="avatar">{initial}</div>'
          f'<div class="info"><h3><a href="jobs/{s}.html">{html.escape(t)}</a></h3>'
          f'<div class="muted">{html.escape(c)} · Remote · US</div></div>'
          + (f'<div class="sal">{html.escape(str(sal))}</div>' if sal else "")
          + f'<a class="apply" href="jobs/{s}.html">Apply</a></article>')
        schema = {"@context": "https://schema.org", "@type": "JobPosting", "title": t,
          "hiringOrganization": {"@type": "Organization", "name": c}, "jobLocationType": "TELECOMMUTE",
          "applicantLocationRequirements": {"@type": "Country", "name": "US"},
          "datePosted": j.get("posted", ""), "description": f"{t} remote job at {c}. Salary upfront."}
        apply = j.get("apply_url") or j.get("url") or APP
        body = (f'<p><a href="../index.html" style="color:#0A7A4A;font-weight:800;text-decoration:none">← Back to all jobs</a></p>'
          f'<article class="card"><div class="avatar">{initial}</div><div class="info"><h1 style="font-size:34px;margin:0">{html.escape(t)}</h1>'
          f'<div class="muted">{html.escape(c)} · Remote · US</div></div>'
          + (f'<div class="sal">{html.escape(str(sal))}</div>' if sal else "") + '</article>'
          f'<p style="font-size:17px;line-height:1.6">Remote US tech role at {html.escape(c)} with salary upfront. '
          f'Apply directly, or get fresh matches every day in the free iOS app.</p>'
          f'<p><a class="btn" href="{html.escape(str(apply))}">Apply now</a> '
          f'<a class="btn" style="background:#141A2E" href="{APP}">Get the free app</a></p>'
          f'<script type="application/ld+json">{json.dumps(schema)}</script>')
        (out / "jobs" / f"{s}.html").write_text(page(f"{t} at {c} — Remote US", f"{t} remote job at {c}. Salary upfront.", body, url))
    hero = (f'<section class="hero"><span class="pill">● Updated every 10-15 minutes</span>'
      f'<h1>Remote US tech jobs,<br><span class="g">salary upfront.</span></h1>'
      f'<p class="sub">Fresh remote roles from top US companies — with the pay range on every listing. No guessing, no ghost jobs.</p>'
      f'<div class="search"><input id="q" type="search" placeholder="Search role or company — try Coinbase" aria-label="Search jobs">'
      f'<a class="btn" href="#jobs">Search</a></div>'
      f'<div class="stats"><div class="stat"><b>{len(jobs):,}</b><span>Open remote roles</span></div>'
      f'<div class="stat"><b>500</b><span>Hiring companies</span></div>'
      f'<div class="stat"><b>$500k+</b><span>Top listed salary</span></div></div></section>')
    banner = (f'<section class="appbanner" id="app"><div><span class="pill">📱 Free iOS app</span>'
      f'<h2>Your next remote job,<br>in your pocket.</h2>'
      f'<p>Get fresh US remote tech jobs with salary upfront, save favorites and apply in minutes — free on iPhone.</p>'
      f'<a class="store" href="{APP}"> Download on the App Store</a></div>'
      f'<div class="phone"><div class="notch"></div><div class="pt">Remote Tech Jobs</div><div class="ps">US SALARY · UPDATED NOW</div>'
      f'<div class="mini"><b>Senior Software Engineer</b><br>Coinbase · Remote US<br><span class="ms">$180k–$220k</span></div>'
      f'<div class="mini"><b>Product Designer</b><br>Stripe · Remote US<br><span class="ms">$160k–$210k</span></div>'
      f'<div class="mini"><b>Data Engineer</b><br>Airbnb · Remote US<br><span class="ms">$170k–$230k</span></div></div></section>')
    index_body = hero + f'<h2 class="sec" id="jobs">Latest remote jobs</h2><p class="muted">Showing <span id="count">{min(len(jobs),500)}</span> roles — type above to filter instantly.</p>' + cards + banner
    (out / "index.html").write_text(page("Remote Tech Jobs: US Salary", "Fresh remote US tech jobs with salary upfront, updated every 10-15 minutes.", index_body, BASE + "/"))
    (out / "sitemap.xml").write_text('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(len(jobs), "vagas,", len(urls), "urls")
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "site/dist")
