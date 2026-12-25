from pathlib import Path
P=Path
P('metric/Joint.html').write_text(P('metric/page.html').read_text().replace('/*code*/',P('gate/planner.js').read_text()+P('metric/browser.js').read_text()))
