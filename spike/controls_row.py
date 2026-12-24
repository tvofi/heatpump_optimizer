"""Throwaway patch for design row 26: controls_row.py <card in> <card out>. Never merged."""
import sys,re
s=open(sys.argv[1]).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('  controlsHtml() {\n','  controlsHtml(ownRow) {\n')
r('<div class="viewctl">','<div class="viewctl${ownRow ? " row" : ""}">')
r('const chart = `${this.view.controlsHtml()}${svg}`;','const chart = `${this.view.controlsHtml(controlsNeedRow(this._chartWidthUsed[expanded ? 1 : 0], plot, geom))}${svg}`;')
r('function renderChart(frame, opts) {','''function controlsNeedRow(widthPx, plot, geom) {
  if (!(widthPx > 0)) return false;
  return VIEWCTL_TOP + _targetMinPx() > (globalThis.__top + 4) * (widthPx / VIEW_W);
}
const VIEWCTL_TOP = 4;
function renderChart(frame, opts) {''')
r('  const top = panels[0].top;\n','  const top = panels[0].top; globalThis.__top = top;\n')
r('      .viewctl button:disabled { opacity: 0.4; cursor: default; }','''      .viewctl.row { position: static; transform: none; justify-content: center; opacity: 1; padding-bottom: 4px; }
      .viewctl button:disabled { opacity: 0.4; cursor: default; }''')
open(sys.argv[2],'w').write(s)
