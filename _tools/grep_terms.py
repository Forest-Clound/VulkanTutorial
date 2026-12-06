"""查全站术语表：python -I -X utf8 grep_terms.py <词> [<词> ...]
每个词按“不区分大小写的子串”匹配英文和中文，列出命中的条目（第三列为 0 表示只作参考、不在页面上显示）。"""
import json
import os
import sys

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_shared', 'glossary.json')
with open(path, encoding='utf-8') as f:
    terms = json.load(f)['terms']
for q in sys.argv[1:]:
    ql = q.lower()
    hits = [t for t in terms if ql in t[0].lower() or (len(t) > 2 and not t[2] and ql in t[1].lower())]
    exact = [t for t in hits if t[0].lower() == ql]
    shown = exact if exact else hits[:int(os.environ.get('GREP_TERMS_MAX', '8'))]
    if not shown:
        print('%-34s -' % q)
    for t in shown:
        print('%-34s %s%s' % (t[0], t[1], '  (隐藏)' if len(t) > 2 and not t[2] else ''))
