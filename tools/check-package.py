"""Check the installable inventory and compare with a previous release when supplied."""
import argparse
import json
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
manifest = '.claude-plugin/plugin.json'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('previous', nargs='?', help='previous release tag or commit')
args = parser.parse_args()
plugin = json.loads((root / manifest).read_text())
skills = {p.parent for p in (root / 'skills').glob('*/*/SKILL.md')}
if len(skills) != len(plugin['skills']) or skills != {root / s for s in plugin['skills']}:
    parser.error('manifest and skill folders disagree')
if len({p.name for p in skills}) != len(skills):
    parser.error('duplicate skill names across kits')
for skill in sorted(skills):
    entry = skill / 'SKILL.md'
    content = entry.read_text(encoding='utf-8')
    header, end, _ = content.removeprefix('---\n').partition('\n---\n')
    if (not content.startswith('---\n') or not end or f'name: {skill.name}' not in header.splitlines()
            or not re.search(r'^description: +\S', header, re.M)):
        parser.error(f'{entry}: expected the directory name and a description')
    # A copied skill must carry its local links and helper files with it.
    for page in [entry, *(skill / 'references').glob('*.md')]:
        body = page.read_text(encoding='utf-8')
        bundled = re.findall(r'\b(?:scripts|references|config)/[\w./-]+\.(?:py|sh|md|json)\b', body)
        links = re.findall(r'\]\((?!https?://)([^)#]+)', body)
        paths = {skill / ref for ref in bundled} | {page.parent / ref for ref in links}
        for path in paths:
            if not path.is_file() or skill not in path.resolve().parents:
                parser.error(f'{page}: missing or external resource {path}')
if f'{len(skills)} SKILLS IN' not in (root / 'assets/banner.svg').read_text():
    parser.error('banner skill count is stale')


def version(value):
    if not re.fullmatch(r'\d+\.\d+\.\d+', value):
        parser.error('expected a numeric major.minor.patch release')
    return tuple(map(int, value.split('.')))


current = version(plugin['version'])
if args.previous:
    previous = subprocess.check_output(['git', 'show', f'{args.previous}:{manifest}'], cwd=root)
    if current <= version(json.loads(previous)['version']):
        parser.error('increase the plugin version before publishing a new release')
print(f"{plugin['name']} {plugin['version']}: {len(skills)} skills")
