"""
Inject data/site_data.json into src/template.html and write index.html.
Run from the repository root:  python scripts/build.py
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
template = open(os.path.join(ROOT, 'src', 'template.html'), encoding='utf-8').read()
data = open(os.path.join(ROOT, 'data', 'site_data.json'), encoding='utf-8').read()
import json
groups_path = os.path.join(ROOT, 'data', 'word_groups.json')
groups = json.load(open(groups_path, encoding='utf-8'))['groups'] if os.path.exists(groups_path) else []
groups_js = json.dumps(groups, ensure_ascii=False).replace('</', '<\\/')
# keep the data from closing the script tag early
data = data.replace('</', '<\\/')
assert template.count('__DATA__') == 1, 'placeholder __DATA__ missing or duplicated'
version = open(os.path.join(ROOT, 'VERSION'), encoding='utf-8').read().strip()
out = template.replace('__DATA__', data).replace('__GROUPS__', groups_js).replace('__VERSION__', version)
assert '__VERSION__' not in out and '__GROUPS__' not in out
with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(out)
print(f'wrote index.html v{version} ({len(out)/1e6:.1f} MB)')
