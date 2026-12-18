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
