#!/usr/bin/env python3
"""Gera site estatico das vagas (sem IA/token). Le jobs.json, gera index + pagina por vaga + sitemap."""
import json, html, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
APP="https://apps.apple.com/app/id6849393719"
BASE="https://tiagovasconcelosseo-lang.github.io/remote-tech-jobs-us-data"
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:80]
CSS="body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;background:#FAF7F0;color:#141A2E;margin:0}main{max-width:900px;margin:auto;padding:24px}header{background:#fff;border-bottom:1px solid #EDE6D6;padding:16px 24px;display:flex;justify-content:space-between;align-items:center}header b{font-size:20px}.btn{background:#0A7A4A;color:#fff;padding:10px 18px;border-radius:99px;text-decoration:none;font-weight:700}.card{background:#fff;border:1px solid #EDE6D6;border-radius:20px;padding:18px;margin:12px 0}.card a{color:#141A2E;text-decoration:none}.sal{color:#0A7A4A;font-weight:800}.muted{color:#6B7280}.app{background:linear-gradient(165deg,#fff,#EFF8EC);border:1px solid #EDE6D6;border-radius:24px;padding:24px;margin:20px 0;text-align:center}h1{font-size:34px;letter-spacing:-.02em}"
def page(title,desc,body,url=""):
 return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{url}"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website"><style>{CSS}</style></head><body><header><b>Remote Tech Jobs: US Salary</b><a class="btn" href="{APP}">Get the free app</a></header><main>{body}<div class="app"><h2>Get job alerts in the app</h2><p class="muted">New remote US tech roles with salary, checked every 10-15 minutes.</p><a class="btn" href="{APP}">Download on the App Store</a></div></main></body></html>'
def main(out):
 data=json.loads((ROOT/"app/www/jobs.json").read_text())
 jobs=data.get("jobs",data) if isinstance(data,dict) else data
 out=Path(out); (out/"jobs").mkdir(parents=True,exist_ok=True)
 cards=""; urls=[BASE+"/"]
 for j in jobs[:500]:
  t=j.get("title",""); c=j.get("company",""); sal=j.get("salary") or j.get("salary_text") or ""
  s=slug(t+"-"+c); url=f"{BASE}/jobs/{s}.html"; urls.append(url)
  cards+=f'<div class="card"><a href="jobs/{s}.html"><b>{html.escape(t)}</b></a><div class="muted">{html.escape(c)} · Remote US</div>'+(f'<div class="sal">{html.escape(str(sal))}</div>' if sal else "")+"</div>"
  schema={"@context":"https://schema.org","@type":"JobPosting","title":t,"hiringOrganization":{"@type":"Organization","name":c},"jobLocationType":"TELECOMMUTE","applicantLocationRequirements":{"@type":"Country","name":"US"},"datePosted":j.get("date") or j.get("posted") or ""}
  body=f'<h1>{html.escape(t)}</h1><p class="muted">{html.escape(c)} · Remote US</p>'+(f'<p class="sal">{html.escape(str(sal))}</p>' if sal else "")+f'<p>Remote tech role at {html.escape(c)}, open to candidates in the United States. See the full description and apply directly on the company page.</p><p><a class="btn" href="{html.escape(j.get("url") or j.get("apply_url") or "#")}">Apply on company site</a></p><script type="application/ld+json">{json.dumps(schema)}</script>'
  (out/"jobs"/f"{s}.html").write_text(page(f"{t} at {c} — Remote US",f"{t} remote job at {c}. Salary upfront.",body,url))
 (out/"index.html").write_text(page("Remote Tech Jobs: US Salary","Fresh remote US tech jobs with salary upfront, updated every 10-15 minutes.",f"<h1>Remote US tech jobs, salary upfront.</h1><p class='muted'>{len(jobs)} open remote roles, collected straight from company career pages.</p>{cards}"))
 (out/"sitemap.xml").write_text('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{u}</loc></url>" for u in urls)+"</urlset>")
 (out/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
 print(len(jobs),"vagas,",len(urls),"urls")
if __name__=="__main__": main(sys.argv[1] if len(sys.argv)>1 else ROOT/"site/dist")
