import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent.parent
site = (root / "index.html").read_text(encoding="utf-8")
blocks = "\n".join(re.findall(r'<script type="application/json" id="d-(?:schools|states|res)">.*?</script>', site, re.S))
categories = re.search(r"const CATS = (\[.*?\]);", site, re.S).group(1)
author = "Anthony Pérez Eisenbarth"
profile = "github.com/atrevidoantonio"

page = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,400;1,400&family=Roboto:wght@400&display=block" rel="stylesheet">
<style>
html,body{{margin:0;width:2400px;height:1260px;background:#FFFFFF;overflow:hidden}}
.copy{{position:absolute;left:128px;top:0;bottom:190px;width:880px;display:flex;flex-direction:column;justify-content:center;color:#1A1A1A}}
blockquote{{margin:0;max-width:820px;text-wrap:balance;font:400 40px/1.42 Spectral,Georgia,serif;color:#4D4D4D;text-indent:-.42em}}
.attribution{{margin-top:22px;max-width:680px;font:400 27px/1.38 Roboto,sans-serif;color:#7F7F7F}}
.fact{{margin:64px 0 0;font:400 66px/1.16 Spectral,Georgia,serif;letter-spacing:-.008em}}
.fact b{{font-weight:400;color:#6B1F1A}}
.source{{margin-top:22px;font:400 27px/1.38 Roboto,sans-serif;color:#7F7F7F}}
h1{{margin:56px 0 0;max-width:760px;font:400 38px/1.25 Spectral,Georgia,serif;color:#1A1A1A}}
.author{{position:absolute;left:128px;bottom:82px;font:italic 400 34px/1.2 Spectral,Georgia,serif;color:#4D4D4D}}
.author span{{margin-left:28px;font:400 27px/1 Roboto,sans-serif;font-style:normal;color:#A6A6A6}}
svg{{position:absolute;left:0;top:0}}
</style></head><body>
<svg id="map" width="2400" height="1260"></svg>
<div class="copy">
<blockquote>“All the Indian there is in the race should be dead. Kill the Indian in him, and save the man.”</blockquote>
<div class="attribution">Richard Henry Pratt, National Conference of Charities and Correction, Denver, 1892</div>
<p class="fact">Between 1828 and 1970, at least <b>3,104</b> Native children died at Indian boarding schools.</p>
<div class="source">The Washington Post, 2024</div>
<h1>Indian Boarding Schools in the United States, <span style="white-space:nowrap">1819–1969</span></h1></div>
<div class="author">{author}<span>{profile}</span></div>
{blocks}
<script src="https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/topojson-client@3.1.0/dist/topojson-client.min.js"></script>
<script>
const read = id => JSON.parse(document.getElementById(id).textContent);
const SCHOOLS = read('d-schools'), STATES = read('d-states'), RES = read('d-res');
const colour = Object.fromEntries({categories}.map(c => [c[0], c[2]]));
const states = topojson.feature(STATES, STATES.objects.states);
const res = topojson.feature(RES, RES.objects[Object.keys(RES.objects)[0]]);
res.features.forEach(f => {{ if (d3.geoArea(f) > 2 * Math.PI) {{ const g = f.geometry; (g.type === 'Polygon' ? [g.coordinates] : g.coordinates).forEach(p => p.forEach(r => r.reverse())); }} }});
const projection = d3.geoAlbersUsa().fitExtent([[1020, 150], [2330, 935]], states);
const path = d3.geoPath(projection);
const svg = d3.select('#map');
svg.append('g').selectAll('path').data(states.features).join('path').attr('d', path).attr('fill', '#FFFFFF').attr('stroke', '#2B2B2B').attr('stroke-width', .6);
svg.append('g').selectAll('path').data(res.features).join('path').attr('d', path).attr('fill', '#E0E0E0').attr('stroke', '#A6A6A6').attr('stroke-width', .4);
svg.append('path').datum(topojson.mesh(STATES, STATES.objects.nation)).attr('d', path).attr('fill', 'none').attr('stroke', '#2B2B2B').attr('stroke-width', .8);
const points = SCHOOLS.map(s => Object.assign(s, {{ p: projection([s.x, s.y]) }})).filter(s => s.p).sort((a, b) => (a.c === 'F') - (b.c === 'F'));
const radius = 1.45 * 3.2;
svg.append('g').selectAll('path').data(points).join('path')
  .attr('transform', d => `translate(${{d.p[0]}},${{d.p[1]}})`)
  .attr('d', d => d3.symbol(d.c === 'F' ? d3.symbolSquare : d3.symbolCircle, Math.PI * radius * radius)())
  .attr('fill', d => colour[d.c])
  .attr('stroke', '#FFFFFF')
  .attr('stroke-width', .9);
document.body.dataset.ready = '1';
</script></body></html>"""

out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "og.png"
html = root / "scripts" / "og_render.html"
html.write_text(page, encoding="utf-8")
with sync_playwright() as p:
    browser = p.chromium.launch()
    tab = browser.new_page(viewport={"width": 2400, "height": 1260})
    tab.goto(html.as_uri())
    tab.wait_for_selector("body[data-ready='1']")
    tab.evaluate("document.fonts.ready")
    tab.screenshot(path=str(out))
    browser.close()
html.unlink()
