#!/usr/bin/env python3
"""Compare each slide's script text with the words in its sketch, in the guion page.

Usage: python3 comparar-guion-boceto.py <guion.html>
Loads the page in headless Chrome, reads BEATS (script) and each #row-<id> .frame (sketch),
and prints per slide the script words missing from the sketch and the sketch words in neither
the script nor its grey lines. Bracketed directions ([foto: …]) are ignored. Exit 1 if any slide has a script word missing from its sketch, or a footnote word that is
not in the script's grey lines. Extra sketch words are listed but don't fail: they are usually
labels the script gives in brackets (logos, chart and ring labels, ▶ video).
"""
import json, re, html, subprocess, sys, tempfile, os

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INJ = r"""<script>addEventListener('load',()=>setTimeout(()=>{const out=[];for(const b of BEATS){if(b.acto)continue;const t=document.createElement('div');t.innerHTML=b.texto;t.querySelectorAll('.que').forEach(e=>e.remove());t.querySelectorAll('*').forEach(e=>{e.before(' ');e.after(' ')});const f=document.querySelector('#row-'+b.id+' .frame');let ft='';if(f){const c=f.cloneNode(true);c.querySelectorAll('.tag,.pie,.ast,.tn.prev,.chips,.com').forEach(e=>e.remove());c.querySelectorAll('*').forEach(e=>{e.before(' ');e.after(' ')});ft=c.textContent}const qt=document.createElement('div');qt.innerHTML=b.texto;const q=[...qt.querySelectorAll('.que')].map(e=>e.textContent).join(' | ');out.push({id:b.id,guion:t.textContent,boceto:ft,que:q,ast:f?[...f.querySelectorAll(':scope > .ast, .tn.nuevo .ast, .tn.entra .ast')].map(e=>e.textContent).join(' | '):''})}const p=document.createElement('pre');p.id='RES';p.textContent=JSON.stringify(out);document.body.appendChild(p)},300));</script></body></html>"""

# Script words that are directions, not screen text: b1 «Marca Agua GDL» = the Agua GDL mark.
DIRECCIONES = {("b1", "marca")}

def words(t):
    t = re.sub(r"\[[^\]]*\]", " ", t)
    return [w.strip(".,:;").lower() for w in re.findall(r"[\wÁÉÍÓÚÑáéíóúñü$%,.]+", t) if w.strip(".,:;")]

src = open(sys.argv[1]).read()
assert src.rstrip().endswith("</body></html>"), "page must end with </body></html>"
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), ".comparar-tmp.html")
    open(p, "w").write(src.rstrip()[: -len("</body></html>")] + INJ)
    try:
        dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--virtual-time-budget=3000", "--dump-dom", "file://" + p], capture_output=True, text=True, timeout=120).stdout
    finally:
        os.remove(p)
data = json.loads(html.unescape(re.search(r'<pre id="RES">(.*?)</pre>', dom, re.S).group(1)))
bad = 0
for x in data:
    if not x["boceto"].strip():
        continue
    g, b, q, a = words(x["guion"]), words(x["boceto"]), words(x["que"]), words(x["ast"])
    miss = [w for w in g if w not in b and (x["id"], w) not in DIRECCIONES]
    extra = [w for w in b if w not in g and w not in q]
    foot = [w for w in a if w not in q]
    if miss or extra or foot:
        print(f"{x['id']}: missing {miss} | extra {extra} | footnote not in script {foot}")
    bad += bool(miss or foot)
print(f"{len(data)} slides checked; {bad} with script words missing or footnote words not in the script")
sys.exit(1 if bad else 0)
