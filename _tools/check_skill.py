"""核对 webpage-translator skill 的文件和基线哈希一致（工程约定：不修改 skill 本体）。
python -I -X utf8 check_skill.py       基线在 _shared/skill_hashes.txt（sha256sum 的输出格式）"""
import hashlib
import os

SKILL = r'C:\Users\lin15\.agents\skills\webpage-translator'
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_shared', 'skill_hashes.txt')
want = {}
with open(base, encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        h, rel = line.split(None, 1)
        want[rel.strip().lstrip('*').replace(chr(92), '/').lstrip('./')] = h.lower()
n = bad = 0
for name in sorted(want):
    path = os.path.join(SKILL, *name.split('/'))
    n += 1
    if not os.path.exists(path):
        bad += 1
        print('missing  %s' % name)
        continue
    with open(path, 'rb') as f:
        got = hashlib.sha256(f.read()).hexdigest()
    if got != want[name]:
        bad += 1
        print('CHANGED  %s' % name)
extra = []
for d, _, files in os.walk(SKILL):
    for fn in files:
        rel = os.path.relpath(os.path.join(d, fn), SKILL).replace(chr(92), '/')
        if rel not in want and '__pycache__' not in rel:
            extra.append(rel)
print('skill files checked: %d, problems: %d, files not in the baseline: %d %s' % (n, bad, len(extra), extra[:5]))
