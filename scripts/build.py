"""
Inject data/site_data.json into src/template.html and write index.html.
Run from the repository root:  python scripts/build.py
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
template = open(os.path.join(ROOT, 'src', 'template.html'), encoding='utf-8').read()
data = open(os.path.join(ROOT, 'data', 'site_data.json'), encoding='utf-8').read()
# keep the data from closing the script tag early
data = data.replace('</', '<\\/')
assert template.count('__DATA__') == 1, 'placeholder __DATA__ missing or duplicated'
version = open(os.path.join(ROOT, 'VERSION'), encoding='utf-8').read().strip()
out = template.replace('__DATA__', data).replace('__VERSION__', version)
assert '__VERSION__' not in out
with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(out)
print(f'wrote index.html v{version} ({len(out)/1e6:.1f} MB)')
