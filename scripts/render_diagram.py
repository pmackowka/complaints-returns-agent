#!/usr/bin/env python3
"""Renderuje diagram sekwencji Mermaid z pliku .md do PNG o tej samej nazwie.

Ikony węzłów n8n wskazują w źródle linie `%% icon <napis w kwadracie>: <plik z icons/ bez .png>`.
Użycie: python3 -B scripts/render_diagram.py workflows/001-test-model-tool.md
"""
import base64
import html
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
# Wersja przypięta, żeby kolejne diagramy wyglądały tak samo
MERMAID = 'https://cdn.jsdelivr.net/npm/mermaid@12.0.0/dist/mermaid.min.js'
MERMAID_SRI = 'sha384-xzghz1GQ5u9HCpVskeDPqMsdogD1yvuMQbEK53+wi+G70+6J1AG0L2cfi9PHjDWI'
ICONS = Path(__file__).parent / 'icons'

PAGE = """<!doctype html><meta charset="utf-8">
<style>html,body{overflow:hidden;margin:0;background:#fff}pre{margin:0}svg{display:block}</style>
<pre class="mermaid">__SOURCE__</pre>
<script src="__MERMAID__" integrity="__SRI__" crossorigin="anonymous"></script>
<script>
const ICONS = __ICONS__;
mermaid.initialize({startOnLoad: false, sequence: {height: 112, useMaxWidth: false}});
mermaid.run().then(() => {
  const used = new Set();
  document.querySelectorAll('svg rect.actor').forEach(rect => {
    const texts = [...rect.parentNode.querySelectorAll('text')];
    const label = texts.map(t => t.textContent).join(' ');
    const key = Object.keys(ICONS).find(k => label.includes(k));
    if (!key) return;
    used.add(key);
    texts.forEach(t => t.setAttribute('y', +t.getAttribute('y') + 26));
    const image = document.createElementNS('http://www.w3.org/2000/svg', 'image');
    image.setAttribute('href', ICONS[key]);
    image.setAttribute('width', 46);
    image.setAttribute('height', 46);
    image.setAttribute('x', +rect.getAttribute('x') + rect.getAttribute('width') / 2 - 23);
    image.setAttribute('y', +rect.getAttribute('y') + 10);
    image.setAttribute('style', 'clip-path: inset(0 round 10px)');
    rect.parentNode.appendChild(image);
  });
  const svg = document.querySelector('svg');
  document.title = 'RESULT ' + JSON.stringify({
    width: +svg.getAttribute('width'),
    height: +svg.getAttribute('height'),
    unused: Object.keys(ICONS).filter(k => !used.has(k)),
  });
});
</script>
"""


def parse_source(markdown):
    """Zwraca źródło pierwszego bloku mermaid i mapę {napis w kwadracie: nazwa ikony}."""
    block = re.search(r'```mermaid\n(.*?)```', markdown, re.S)
    if not block or not block[1].lstrip().startswith('sequenceDiagram'):
        raise ValueError('Brak bloku mermaid z sequenceDiagram.')
    source = block[1]
    return source, dict(re.findall(r'^\s*%% icon (.+?): (\S+)\s*$', source, re.M))


def chrome(*args):
    command = [CHROME, '--headless', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=10000', *args]
    return subprocess.run(command, check=True, capture_output=True, text=True, timeout=90).stdout


def render(md_path):
    source, icon_names = parse_source(md_path.read_text(encoding='utf-8'))
    icons = {
        label: 'data:image/png;base64,' + base64.b64encode((ICONS / f'{name}.png').read_bytes()).decode()
        for label, name in icon_names.items()
    }
    page = (PAGE.replace('__MERMAID__', MERMAID).replace('__SRI__', MERMAID_SRI)
            .replace('__ICONS__', json.dumps(icons)).replace('__SOURCE__', html.escape(source)))
    with tempfile.TemporaryDirectory() as tmp:
        page_path = Path(tmp) / 'diagram.html'
        page_path.write_text(page, encoding='utf-8')
        # Pierwszy przebieg mierzy diagram, drugi robi zrzut w dokładnie tym rozmiarze
        title = re.search(r'<title>RESULT (.*?)</title>', chrome('--dump-dom', page_path.as_uri()))
        if not title:
            sys.exit('Diagram się nie narysował: sprawdź składnię Mermaid i dostęp do sieci.')
        result = json.loads(html.unescape(title[1]))
        if result['unused']:
            sys.exit(f"Ikony bez pasującego kwadratu: {', '.join(result['unused'])}")
        png = md_path.with_suffix('.png')
        chrome('--force-device-scale-factor=2',
               f"--window-size={math.ceil(result['width'])},{math.ceil(result['height'])}",
               f'--screenshot={png}', page_path.as_uri())
    print(f'Zapisano {png.name}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    render(Path(sys.argv[1]).resolve())
