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
html,body{{margin:0;width:2400px;height:1260px;background:#1D1E21;overflow:hidden}}
.copy{{position:absolute;left:128px;top:330px;width:900px;color:#ECEBE7}}
h1{{margin:0;font:400 78px/1.16 Spectral,Georgia,serif;letter-spacing:-.005em}}
blockquote{{margin:62px 0 0;max-width:800px;font:400 42px/1.42 Spectral,Georgia,serif;color:#C9C8C2;text-indent:-.42em}}
.attribution{{margin-top:30px;max-width:680px;font:400 29px/1.38 Roboto,sans-serif;color:#8E8D88}}
.author{{position:absolute;left:128px;bottom:82px;font:italic 400 34px/1.2 Spectral,Georgia,serif;color:#C9C8C2}}
.author span{{margin-left:28px;font:400 27px/1 Roboto,sans-serif;font-style:normal;color:#7E7D78}}
svg{{position:absolute;left:0;top:0}}
</style></head><body>
<svg id="map" width="2400" height="1260"></svg>
<div class="copy"><h1>Indian Boarding Schools in the United States, 1819–1969</h1>
<blockquote>“All the Indian there is in the race should be dead. Kill the Indian in him, and save the man.”</blockquote>
<div class="attribution">Richard Henry Pratt, National Conference of Charities and Correction, Denver, 1892</div></div>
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
svg.append('g').selectAll('path').data(states.features).join('path').attr('d', path).attr('fill', '#4D4E55').attr('stroke', '#3A3B40').attr('stroke-width', .7);
svg.append('g').selectAll('path').data(res.features).join('path').attr('d', path).attr('fill', '#66676E');
svg.append('path').datum(topojson.mesh(STATES, STATES.objects.nation)).attr('d', path).attr('fill', 'none').attr('stroke', '#6E6F76').attr('stroke-width', .7);
const points = SCHOOLS.map(s => Object.assign(s, {{ p: projection([s.x, s.y]) }})).filter(s => s.p).sort((a, b) => (b.d || 0) - (a.d || 0));
svg.append('g').selectAll('circle').data(points).join('circle')
  .attr('cx', d => d.p[0]).attr('cy', d => d.p[1])
  .attr('r', d => 1.45 * (d.d ? 2.8 + 0.75 * Math.sqrt(d.d) : 3.2))
  .attr('fill', d => d.c === 'U' ? 'none' : colour[d.c])
  .attr('stroke', d => d.c === 'U' ? '#9A9BA1' : 'rgba(20,20,22,.55)')
  .attr('stroke-width', d => d.c === 'U' ? 1.1 : .7);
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
