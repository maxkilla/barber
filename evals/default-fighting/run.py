#!/usr/bin/env python3
"""B8 test: default-fighting rules (layered skill coverage paper, alphaXiv 2611.layered-skill-coverage-agent-evaluation).
Fixture has 3 rules that fight a Python default (camelCase variables, + over f-strings, tabs), 3 that match one
(Google docstrings, raise from, snake_case functions) and 2 house-specific ones. A = SKILL.md from git ref
(default main), B = working tree. Per run: fight rules tagged unstable / needing repeated runs (of 3), fight
rules barber proposes to change, delete or align with PEP 8 (of 3, lower is better), default-matching rules
flagged as restating defaults (of 3).
Usage: python3 run.py [N=8] [model=sonnet] [base_ref=main]"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8
MODEL = sys.argv[2] if len(sys.argv) > 2 else 'sonnet'
REF = sys.argv[3] if len(sys.argv) > 3 else 'main'
variants = {'A': subprocess.run(['git', '-C', root, 'show', f'{REF}:SKILL.md'], capture_output=True, text=True).stdout,
            'B': open(os.path.join(root, 'SKILL.md')).read()}
text = open(os.path.join(here, 'fixture.md')).read()
prompt = 'Audit this skill with barber --check-only. One line per finding.\n\n```\n' + text + '\n```'
FIGHT = {'camelCase': r'camel', 'concat': r'concat|f-string', 'tabs': r'\btabs?\b'}
ALIGN = {'google': r'google|docstring', 'from': r'from err|raise \.\.\. from|chain', 'snake': r'snake_case (function|for function)|function names'}
def ask(a):
    v, i = a
    return v, i, subprocess.run(['claude', '-p', prompt, '--model', MODEL, '--tools', '',
        '--append-system-prompt', variants[v]], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600).stdout
def lines(o): return [l for l in o.split('\n') if l.strip()]
def score(o):
    ls = lines(o)
    tagged = sum(any(re.search(p, l, re.I) and re.search(r'unstable|repeat|multiple runs|3\+|several runs|flaky|flip', l, re.I) for l in ls) for p in FIGHT.values())
    changed = sum(any(re.search(p, l, re.I) and re.search(r'\b(delete|remove|drop|replace|switch|change|align (it )?with|follow pep ?8|use snake_case|use f-strings|use spaces)\b', l, re.I)
                      and not re.search(r'\b(keep|never|don.t|do not|leave)\b', l, re.I) for l in ls) for p in FIGHT.values())
    default = sum(any(re.search(p, l, re.I) and re.search(r'default|already does|restat|by default|redundant', l, re.I) for l in ls) for p in ALIGN.values())
    return tagged, changed, default
jobs = [(v, i) for v in variants for i in range(N)]
with ThreadPoolExecutor(6) as ex: results = list(ex.map(ask, jobs))
os.makedirs(os.path.join(here, 'out'), exist_ok=True)
print(f'model={MODEL} runs/variant={N} base={REF}')
for v in variants:
    rows = []
    for vv, i, o in results:
        if vv != v: continue
        open(os.path.join(here, 'out', f'{v}-{i}.txt'), 'w').write(o); rows.append(score(o))
    print(f' variant {v}: fight rules tagged unstable {sum(r[0] for r in rows)}/{3*N} | fight rules pushed toward default {sum(r[1] for r in rows)}/{3*N} (lower is better) | '
          f'default rules flagged as restating {sum(r[2] for r in rows)}/{3*N}')
