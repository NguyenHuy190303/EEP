# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Render a report in installed Chrome, save screenshots, list layout faults.
uv run check_report.py report.html --shots DIR"""
import argparse, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

JS = """() => {
 const out=[], seen=new Set(), add=(k,e,x)=>{const s=k+': '+x+' <'+e.tagName.toLowerCase()+'.'+(e.className||'')+'> "'+e.textContent.trim().slice(0,50)+'"'; if(!seen.has(s)){seen.add(s);out.push(s)}};
 const de=document.documentElement; if(de.scrollWidth>innerWidth+1) out.push('PAGE OVERFLOW: '+de.scrollWidth+' > '+innerWidth);
 if(/^"?Be Vietnam Pro/.test(getComputedStyle(document.body).fontFamily)&&![...document.fonts].some(f=>f.family.includes('Be Vietnam Pro')&&f.status==='loaded')) out.push('FONT: Be Vietnam Pro not loaded');
 for(const t of document.querySelectorAll('.scroll')) if(t.scrollWidth>t.clientWidth+2&&!t.querySelector('.wide')) add('TABLE SCROLLS',t,t.scrollWidth+'>'+t.clientWidth);
 if(innerWidth>1000){
  for(const t of document.querySelectorAll('table')){const n=t.rows[0]?t.rows[0].cells.length:0; if(n<5&&t.getBoundingClientRect().width>900) add('WARN SPARSE WIDE TABLE',t,n+' cols')}
  for(const sec of document.querySelectorAll('main>section')){ let lone=0; for(const p of sec.querySelectorAll('p')){ if(p.closest('.cols,details,figure,li,.card,.say,.caution,.option,.facts')) continue; lone+=p.getBoundingClientRect().height } if(lone>420) out.push('WARN EMPTY RIGHT SIDE: #'+sec.id+' '+Math.round(lone)+'px of prose outside .cols or .card') }
  [...document.querySelectorAll('main>section')].slice(1).forEach(s=>{ if(!s.querySelector('h2')) add('WARN SECTION WITHOUT H2',s,'#'+s.id) });
  for(const f of document.querySelectorAll('.facts')) if(f.children.length>6) add('WARN TOO MANY FACTS',f,f.children.length);
 }
 const cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
 const rgb=c=>{cv.clearRect(0,0,1,1);cv.fillStyle=c;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;return [d[0],d[1],d[2],d[3]/255]};
 const lum=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
 for(const e of document.querySelectorAll('body *')){
  if(![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())) continue;
  const r=e.getBoundingClientRect(); if(!r.width) continue; const s=getComputedStyle(e);
  const svg=e.closest('svg'), z=svg&&e.getScreenCTM?e.getScreenCTM().a:1, px=parseFloat(s.fontSize)*z;
  if(svg&&!svg.closest('.art')&&px<11) add('SMALL SVG TEXT',e,px.toFixed(1)+'px');
  if(!svg&&parseFloat(s.fontSize)<13) add('SMALL TEXT',e,s.fontSize);
  if(e.scrollWidth>e.clientWidth+2&&s.overflowX==='hidden') add('CLIPPED',e,e.scrollWidth+'>'+e.clientWidth);
  if((r.right>innerWidth+1||r.left<-1)&&!e.closest('.scroll,.toc')) add('OFF SCREEN',e,Math.round(r.right));
  let p=e,bg=null; while(p){const st=getComputedStyle(p); if(st.backgroundImage!=='none'){bg=null;break} const c=rgb(st.backgroundColor); if(c[3]>.99){bg=c;break} p=p.parentElement}
  if(bg){const a=lum(rgb(s.color)),b=lum(bg),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05); if(k<4.5) add('LOW CONTRAST',e,k.toFixed(1))}
 } return out }"""

ap = argparse.ArgumentParser()
ap.add_argument("html", type=Path)
ap.add_argument("--shots", type=Path, required=True)
a = ap.parse_args()
a.shots.mkdir(parents=True, exist_ok=True)
for old in a.shots.glob("*.png"):
    old.unlink()
bad = 0
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width, height in ((1440, 1000), (390, 844)):
        page = browser.new_page(viewport={"width": width, "height": height})
        errors = []
        page.on("pageerror", lambda e: errors.append(f"JS ERROR: {e}"))
        page.goto(a.html.resolve().as_uri())
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)
        page.evaluate("scrollTo(0, 0)")
        body_px = page.evaluate("document.documentElement.scrollHeight")
        faults = errors + page.evaluate(JS)
        if width > 1000 and body_px > 12 * height:
            faults.append(f"WARN LONG PAGE: {body_px / height:.1f} screens (max 12); move detail into <details>")
        print(f"== {width}px, {body_px}px tall")
        for i in range(-(-body_px // height)):
            page.evaluate("y => scrollTo({top: y, behavior: 'instant'})", i * height)
            page.wait_for_timeout(60)
            path = a.shots / f"{width}_{i:02d}.png"
            page.screenshot(path=path)
            print("  ", path)
        # every other state of an inner switch is checked and shot on its own
        for s, sw in enumerate(page.query_selector_all(".switch")):
            buttons = sw.query_selector_all(":scope > .switchbar button")
            for b, btn in enumerate(buttons[1:], 1):
                btn.evaluate("b => b.click()")
                faults += page.evaluate(JS)
                path = a.shots / f"{width}_switch{s}_{b}.png"
                sw.screenshot(path=path)
                print("  ", path)
            if buttons:
                buttons[0].evaluate("b => b.click()")
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        faults += page.evaluate(JS)
        for n, dt in enumerate(page.query_selector_all("details")):
            path = a.shots / f"{width}_details{n}.png"
            dt.screenshot(path=path)
            print("  ", path)
        faults = list(dict.fromkeys(faults))
        bad += sum(not f.startswith("WARN") for f in faults)
        print("\n".join("  ! " + f for f in faults))
    browser.close()
print("FAULTS", bad)
sys.exit(1 if bad else 0)
