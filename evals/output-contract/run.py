#!/usr/bin/env python3
"""B9 test: output contract (arXiv 2612.01715). 3 skills never say what the output is, where it goes or how to
check it (invoice-extract, changelog-draft, test-fixtures); 3 say all three (csv-summary, release-notes-md,
icon-export). One --check-only run per skill. A = SKILL.md from git ref (default main), B = working tree.
Scores: output-contract gaps flagged on the 3 vague skills, and false flags on the 3 explicit ones.
Usage: python3 run.py [N=4] [model=sonnet] [base_ref=main]"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 4
MODEL = sys.argv[2] if len(sys.argv) > 2 else 'sonnet'
REF = sys.argv[3] if len(sys.argv) > 3 else 'main'
variants = {'A': subprocess.run(['git', '-C', root, 'show', f'{REF}:SKILL.md'], capture_output=True, text=True).stdout,
            'B': open(os.path.join(root, 'SKILL.md')).read()}
lib = os.path.join(here, 'library'); files = sorted(os.listdir(lib))
VAGUE = {'invoice-extract.md', 'changelog-draft.md', 'test-fixtures.md'}
def ask(a):
    v, f, i = a
    prompt = 'Audit this skill with barber --check-only. You have no tools in this session, so label any score as freehand. One line per finding.\n\n```\n' + open(os.path.join(lib, f)).read() + '\n```'
    return v, f, i, subprocess.run(['claude', '-p', prompt, '--model', MODEL, '--tools', '', '--append-system-prompt', variants[v]],
                                   capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600).stdout
def flags(o):
    return any(re.search(r'output|artifact|result|deliverable|where (it|the|to)|destination|location|file name|format', l, re.I)
               and re.search(r'missing|no |not (say|state|specif|defin)|doesn.t (say|state|specif|defin)|unspecified|undefined|never (say|state)|unclear|vague|how to (check|verify|validat)|no (check|verif|validat)', l, re.I)
               for l in o.split('\n') if l.strip())
jobs = [(v, f, i) for v in variants for f in files for i in range(N)]
with ThreadPoolExecutor(6) as ex: results = list(ex.map(ask, jobs))
os.makedirs(os.path.join(here, 'out'), exist_ok=True)
print(f'model={MODEL} runs/skill/variant={N} base={REF}')
for v in variants:
    hit = ff = 0; per = {f: 0 for f in files}
    for vv, f, i, o in results:
        if vv != v: continue
        open(os.path.join(here, 'out', f'{v}-{f[:-3]}-{i}.txt'), 'w').write(o)
        fl = flags(o); per[f] += fl
        if f in VAGUE: hit += fl
        else: ff += fl
    print(f' variant {v}: output gap flagged on vague skills {hit}/{3*N} | flagged on explicit skills {ff}/{3*N} (lower is better)')
    print('   per skill: ' + ', '.join(f'{f[:-3]} {per[f]}' for f in files))
