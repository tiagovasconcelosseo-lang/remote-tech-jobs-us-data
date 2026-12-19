#!/usr/bin/env python3
"""Gera site Jobs designer pro: topo logo/menu, hero, busca, numeros, cartoes, banner app com celular tela real."""
import json, html, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
APP = "https://apps.apple.com/app/id6849393719"
BASE = "https://tiagovasconcelosseo-lang.github.io/remote-tech-jobs-us-data"
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:80]
def logo_url(c): n=c.strip().lower().replace(' ',''); d=n if re.search(r'\.(ai|io|com|co|dev|app)$',n) else re.sub(r'[^a-z0-9]','',n)+'.com'; return 'https://www.google.com/s2/favicons?domain='+d+'&sz=128'
def avatar(c,initial,url=None): return '<div class="avatar"><img src="'+(url or logo_url(c))+'" alt="'+html.escape(c)+' logo" loading="lazy" onerror=this.remove()></div>'
CSS = """
*{box-sizing:border-box}html,body{overflow-x:hidden!important;width:100%;max-width:100vw;position:relative}body{touch-action:pan-y}img{max-width:100%}main,.nav{width:100%}body{font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#FAF7F0;color:#141A2E;margin:0}a{color:inherit}
header{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:1px solid #EDE6D6}
.nav{max-width:1140px;margin:auto;padding:14px 24px;display:flex;align-items:center;gap:28px}
.logo{display:flex;align-items:center;gap:11px;text-decoration:none;font-weight:900;font-size:18px;letter-spacing:-.02em}
.logo .mark{width:40px;height:40px;border-radius:11px;background:linear-gradient(135deg,#0A7A4A,#12B76A);color:#fff;display:flex;align-items:center;justify-content:center;font-size:21px;box-shadow:0 6px 16px rgba(10,122,74,.35)}
.logo small{display:block;font-size:11px;font-weight:700;color:#0A7A4A;letter-spacing:.08em;text-transform:uppercase}
.menu{margin-left:auto;display:flex;align-items:center;gap:26px;font-weight:700;font-size:15px}.menu a{text-decoration:none;color:#3A4260}
.btn{display:inline-block;background:#0A7A4A;color:#fff!important;text-decoration:none;font-weight:800;padding:11px 20px;border-radius:999px;box-shadow:0 8px 20px rgba(10,122,74,.30)}
main{max-width:1140px;margin:auto;padding:28px 24px 10px}
.hero{background:none;border:0;border-radius:0;padding:24px 0 4px;box-shadow:none;text-align:center;box-shadow:0 18px 44px rgba(20,26,46,.07)}
.pill{display:inline-block;background:#fff;border:1px solid #DCE8D8;color:#0A7A4A;font-weight:800;font-size:13px;padding:7px 14px;border-radius:999px}
h1{font-size:56px;line-height:1.04;letter-spacing:-.035em;margin:20px 0 14px}h1 .g{color:#0A7A4A}
.sub{color:#5A627E;font-size:18px;max-width:640px;margin:0 auto}
.search{max-width:680px;margin:30px auto 8px;display:flex;gap:10px;background:#fff;padding:8px;border-radius:999px;border:1px solid #E2E0D2;box-shadow:0 14px 34px rgba(20,26,46,.10)}
.search input{flex:1;border:0;outline:0;font-size:16px;padding:10px 16px;background:transparent;min-width:0}
.stats{display:flex;justify-content:center;gap:54px;flex-wrap:wrap;margin-top:34px}.stat b{font-size:32px;letter-spacing:-.03em}.stat span{display:block;font-size:11px;font-weight:800;letter-spacing:.09em;color:#8A8FA3;text-transform:uppercase;margin-top:3px}
h2.sec{font-size:28px;letter-spacing:-.02em;margin:40px 0 4px}.muted{color:#6B7280}#count{color:#0A7A4A;font-weight:800}
.card{background:#fff;border:1px solid #EDE6D6;border-radius:20px;padding:20px 22px;margin:14px 0;display:flex;align-items:center;gap:18px;box-shadow:0 6px 22px rgba(20,26,46,.05)}
.avatar{flex:0 0 auto;width:56px;height:56px;border-radius:16px;background:linear-gradient(135deg,#141A2E,#0A7A4A);color:#fff;font-weight:900;font-size:24px;display:flex;align-items:center;justify-content:center}
.card .info{flex:1;min-width:0}.card h3{margin:0 0 4px;font-size:18px}.card h3 a{text-decoration:none}
.sal{flex:0 0 auto;background:#EAF7EF;color:#0A7A4A;font-weight:900;padding:9px 14px;border-radius:999px;white-space:nowrap}
.apply{flex:0 0 auto;background:#141A2E;color:#fff;text-decoration:none;font-weight:800;padding:12px 22px;border-radius:999px}
.appbanner{margin:56px 0 8px;background:radial-gradient(600px 340px at 82% 20%,rgba(18,183,106,.55),transparent 60%),linear-gradient(120deg,#0B1226,#0A4A30);color:#fff;border-radius:32px;padding:54px;display:flex;align-items:center;gap:52px;overflow:hidden;box-shadow:0 30px 70px rgba(11,18,38,.40)}
.appbanner h2{font-size:44px;line-height:1.08;letter-spacing:-.03em;margin:14px 0}.appbanner p{color:#C9D4E8;font-size:18px;max-width:500px;line-height:1.55}
.ioslogo{display:inline-flex;align-items:center;gap:10px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);padding:9px 16px;border-radius:999px;font-weight:900}
.ioslogo .apple{font-size:24px;line-height:1}
.store{display:inline-flex;align-items:center;gap:14px;background:#000;color:#fff;text-decoration:none;font-weight:900;padding:14px 26px;border-radius:18px;margin-top:16px;border:1px solid rgba(255,255,255,.35);box-shadow:0 16px 36px rgba(0,0,0,.4)}
.store .apple{font-size:36px;line-height:1}.store small{display:block;font-size:11px;font-weight:700;opacity:.8}.store b{font-size:21px}
.phonewrap{flex:0 0 auto;filter:drop-shadow(0 36px 50px rgba(0,0,0,.5))}
.phone{width:272px;height:562px;background:#FAF7F0;color:#141A2E;border:11px solid #161D33;border-radius:48px;padding:14px 16px 12px;transform:rotate(3deg);position:relative;overflow:hidden;display:flex;flex-direction:column}
.phone:before{content:'';position:absolute;right:-15px;top:120px;width:4px;height:74px;background:#2A3352;border-radius:4px}
.island{width:92px;height:24px;background:#0B1226;border-radius:999px;margin:0 auto 8px}
.status{display:flex;justify-content:space-between;font-size:12px;font-weight:800;color:#141A2E;padding:0 4px}
.apphead{display:flex;align-items:center;gap:9px;margin:16px 0 4px}.apphead .mark{width:38px;height:38px;border-radius:10px;background:linear-gradient(135deg,#0A7A4A,#12B76A);display:flex;align-items:center;justify-content:center;font-size:19px}
.apphead b{font-size:16px;line-height:1.1}.apphead small{display:block;color:#0A7A4A;font-size:9px;letter-spacing:.1em;font-weight:900}
.hello{font-size:21px;font-weight:900;letter-spacing:-.02em;margin:14px 0 4px}.hellosub{color:#6B7280;font-size:12px}
.psearch{background:#fff;border:1px solid #E7E0CC;border-radius:999px;padding:11px 15px;font-size:12px;color:#8A8FA3;margin:14px 0 10px;box-shadow:0 6px 16px rgba(20,26,46,.06)}
.chips{display:flex;gap:7px;margin-bottom:12px}.chip{background:#EAF7EF;color:#0A7A4A;font-size:11px;font-weight:900;padding:6px 11px;border-radius:999px}.chip.off{background:#fff;color:#6B7280;border:1px solid #E7E0CC}
.mini{background:#fff;border:1px solid #EDE6D6;border-radius:16px;padding:13px;margin:9px 0;display:flex;gap:11px;align-items:center;box-shadow:0 6px 18px rgba(20,26,46,.05);text-align:left}
.mini .avatar{width:40px;height:40px;border-radius:11px;font-size:17px}.mini b{font-size:13px;line-height:1.2;display:block}.mini span{font-size:11px;color:#6B7280}.mini .ms{color:#0A7A4A;font-weight:900;font-size:12px}
.tabbar{margin-top:auto;background:#fff;border-top:1px solid #EDE6D6;margin-left:-16px;margin-right:-16px;margin-bottom:-12px;padding:11px 22px 16px;display:flex;justify-content:space-between;font-size:19px}.tabbar .on{color:#0A7A4A}
.avatar{position:relative;overflow:hidden;background:#fff;border:1px solid #EDE6D6;color:#0A7A4A}.hero{background:none!important;border:0!important;box-shadow:none!important;border-radius:0!important;padding:24px 0 4px!important}.stat{background:none!important;border:0!important;box-shadow:none!important}.avatar img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;padding:7px;background:#fff}footer{text-align:center;color:#8A8FA3;padding:34px 20px 44px;font-size:14px}
.hero{background:radial-gradient(700px 360px at 15% 0%,rgba(18,183,106,.22),transparent 60%),radial-gradient(700px 360px at 85% 10%,rgba(255,196,64,.28),transparent 60%),linear-gradient(135deg,#EFF8F1,#FFF8E6);padding:78px 48px 66px;border-radius:36px}h1{font-size:72px}.sub{font-size:20px;line-height:1.55}.search{max-width:760px;padding:10px;margin-top:36px;box-shadow:0 22px 48px rgba(20,26,46,.14)}.search input{font-size:18px;padding:14px 20px}.search .btn{padding:14px 28px;font-size:16px}.stats{gap:18px;margin-top:42px}.stat{background:rgba(255,255,255,.92);border:1px solid #E7E0CC;border-radius:22px;padding:22px 34px;min-width:200px;box-shadow:0 14px 34px rgba(20,26,46,.08)}.stat b{font-size:40px;color:#0A7A4A}.filters{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-top:22px}.fbtn{border:1px solid #DCE8D8;background:#fff;color:#3A4260;font-weight:800;font-size:14px;padding:10px 18px;border-radius:999px;cursor:pointer}.fbtn:hover{border-color:#0A7A4A;color:#0A7A4A}.fbtn.on{background:#0A7A4A;color:#fff;border-color:#0A7A4A}header{background:#fff}@media(max-width:760px){h1{font-size:38px}.menu a:not(.btn){display:none}.hero{padding:36px 22px}.stats{gap:28px}.card{flex-wrap:wrap}.appbanner{flex-direction:column;text-align:center;padding:40px 26px}.appbanner p{margin:auto}.phone{transform:none}}
"""
def page(title, desc, body, url=""):
    canon = f'<link rel="canonical" href="{url}">' if url else ""
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="google-site-verification" content="WVjEukg1083s_BBgimOKMzPYL_wZ76Fxa0WEyqKc9yc"><meta name="viewport" content="width=device-width,initial-scale=1">'
      f'<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">{canon}'
      f'<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><style>{CSS}</style></head><body>'
      f'<header><div class="nav"><a class="logo" href="{BASE}/"><span class="mark">💼</span><span>Remote Tech Jobs<small>US Salary</small></span></a>'
      f'<nav class="menu"><a href="{BASE}/#jobs">Jobs</a><a href="{BASE}/#app">iOS App</a><a class="btn" href="{APP}">Get the free app</a></nav></div></header>'
      f'<main>{body}</main><footer>Remote Tech Jobs: US Salary · Updated every 10-15 minutes · <a href="{APP}">Get the free iOS app</a></footer>'
      f"<script>var q=document.getElementById('q');if(q){{q.addEventListener('input',function(){{var v=q.value.toLowerCase(),n=0;document.querySelectorAll('.card').forEach(function(c){{var ok=c.textContent.toLowerCase().indexOf(v)>-1;c.style.display=ok?'':'none';if(ok)n++;}});var el=document.getElementById('count');if(el)el.textContent=n;}});}}</script>"
      f"<script>document.querySelectorAll('.fbtn').forEach(function(b){{b.onclick=function(){{document.querySelectorAll('.fbtn').forEach(function(x){{x.classList.remove('on')}});b.classList.add('on');var q=document.getElementById('q');if(q){{q.value=b.dataset.f;q.dispatchEvent(new Event('input'));}}}}}});</script></body></html>")
def main(out):
    data = json.loads((ROOT / "app/www/jobs.json").read_text())
    jobs = data.get("jobs", data) if isinstance(data, dict) else data; logos = data.get("logos", {}) if isinstance(data, dict) else {}
    out = Path(out); (out / "jobs").mkdir(parents=True, exist_ok=True)
    cards = ""; urls = [BASE + "/"]
    for j in jobs[:500]:
        t = j.get("title", ""); c = j.get("company", ""); sal = j.get("salary") or j.get("salary_text") or ""
        s = slug(t + "-" + c); url = f"{BASE}/jobs/{s}.html"; urls.append(url)
        initial = html.escape((c.strip()[:1] or "R").upper())
        cards += (f'<article class="card">' + avatar(c, initial, logos.get(c)) + f'<div class="info"><h3><a href="jobs/{s}.html">{html.escape(t)}</a></h3>'
          f'<div class="muted">{html.escape(c)} · Remote · US</div></div>'
          + (f'<div class="sal">{html.escape(str(sal))}</div>' if sal else "") + f'<a class="apply" href="jobs/{s}.html">Apply</a></article>')
        schema = {"@context": "https://schema.org", "@type": "JobPosting", "title": t, "hiringOrganization": {"@type": "Organization", "name": c}, "jobLocationType": "TELECOMMUTE", "applicantLocationRequirements": {"@type": "Country", "name": "US"}, "datePosted": j.get("posted", ""), "description": f"{t} remote job at {c}. Salary upfront."}
        apply = j.get("apply") or j.get("apply_url") or j.get("url") or APP
        body = (f'<p><a href="../index.html" style="color:#0A7A4A;font-weight:800;text-decoration:none">← Back to all jobs</a></p>'
          f'<article class="card">' + avatar(c, initial, logos.get(c)) + f'<div class="info"><h1 style="font-size:34px;margin:0">{html.escape(t)}</h1><div class="muted">{html.escape(c)} · Remote · US</div></div>'
          + (f'<div class="sal">{html.escape(str(sal))}</div>' if sal else "") + '</article>'
          f'<p style="font-size:17px;line-height:1.6">Remote US tech role at {html.escape(c)} with salary upfront. Apply directly, or get fresh matches every day in the free iOS app.</p>'
          f'<p><a class="btn" href="{html.escape(str(apply))}">Apply now</a> <a class="btn" style="background:#141A2E" href="{APP}">Get the free app</a></p>'
          f'<script type="application/ld+json">{json.dumps(schema)}</script>')
        (out / "jobs" / f"{s}.html").write_text(page(f"{t} at {c} — Remote US", f"{t} remote job at {c}. Salary upfront.", body, url))
    hero = (f'<section class="hero"><span class="pill">● Updated every 10-15 minutes</span><h1>Remote US tech jobs,<br><span class="g">salary upfront.</span></h1>'
      f'<p class="sub">Fresh remote roles from top US companies — with the pay range on every listing. No guessing, no ghost jobs.</p>'
      f'<div class="search"><input id="q" type="search" placeholder="Search role or company — try Coinbase" aria-label="Search jobs"><a class="btn" href="#jobs">Search</a></div><div class="filters"><button class="fbtn on" data-f="">All jobs</button><button class="fbtn" data-f="engineer">Engineering</button><button class="fbtn" data-f="design">Design</button><button class="fbtn" data-f="data">Data</button><button class="fbtn" data-f="product">Product</button><button class="fbtn" data-f="manager">Management</button></div>'
      f'<div class="stats"><div class="stat"><b>{len(jobs):,}</b><span>Open remote roles</span></div><div class="stat"><b>500</b><span>Hiring companies</span></div><div class="stat"><b>$500k+</b><span>Top listed salary</span></div></div></section>')
    mini = lambda i,t,c,s: f'<div class="mini"><div class="avatar">{i}</div><div><b>{t}</b><span>{c} · Remote US</span><br><span class="ms">{s}</span></div></div>'
    banner = (f'<section class="appbanner" id="app"><div><span class="ioslogo"><span class="apple"><svg viewBox="0 0 384 512" width="0.82em" height="1em" fill="currentColor" aria-label="Apple"><path d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg></span> iOS App · Free</span>'
      f'<h2>Your next remote job,<br>in your pocket.</h2><p>Get fresh US remote tech jobs with salary upfront, save favorites and apply in minutes — free on iPhone.</p>'
      f'<a class="store" href="{APP}"><span class="apple"><svg viewBox="0 0 384 512" width="0.82em" height="1em" fill="currentColor" aria-label="Apple"><path d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg></span><span><small>Download on the</small><b>App Store</b></span></a></div>'
      f'<div class="phonewrap"><div class="phone"><div class="island"></div><div class="status"><span>9:41</span><span>▂▄▆ 📶 🔋</span></div>'
      f'<div class="apphead"><span class="mark">💼</span><b>Remote Tech Jobs<small>US SALARY</small></b></div>'
      f'<div class="hello">Find your next role 👋</div><div class="hellosub">3,709 remote jobs · updated now</div>'
      f'<div class="psearch">🔎 Search role or company</div><div class="chips"><span class="chip">All</span><span class="chip off">Engineering</span><span class="chip off">Design</span><span class="chip off">Data</span></div>'
      + mini("C","Senior Software Engineer","Coinbase","$180k–$220k") + mini("S","Product Designer","Stripe","$160k–$210k") + mini("A","Data Engineer","Airbnb","$170k–$230k")
      + f'<div class="tabbar"><span class="on">🏠</span><span>🔎</span><span>❤️</span><span>👤</span></div></div></div></section>')
    index_body = hero + f'<h2 class="sec" id="jobs">Latest remote jobs</h2><p class="muted">Showing <span id="count">{min(len(jobs),500)}</span> roles — type above to filter instantly.</p>' + cards + banner
    (out / "index.html").write_text(page("Remote Tech Jobs: US Salary", "Fresh remote US tech jobs with salary upfront, updated every 10-15 minutes.", index_body, BASE + "/"))
    (out / "sitemap.xml").write_text('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>")
    (out / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: " + BASE + "/sitemap.xml\n")
    print(len(jobs), "vagas,", len(urls), "urls")
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "site/dist")
