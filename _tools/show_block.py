"""看一个块的原文和译文：python -I -X utf8 show_block.py <页面id> <块号> [<块号> ...]
页面 id 里的 / 可以照常写。只读，不改任何文件。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vt  # noqa: E402

pid = vt.norm_id(sys.argv[1])
src = {bid: txt for bid, _, txt in vt.read_blocks(pid)}
zh = vt.read_zh(pid)
for bid in sys.argv[2:]:
    print('=== %s %s' % (pid, bid))
    print('EN: ' + src.get(bid, '(无)'))
    print('ZH: ' + zh.get(bid, '(无)'))
    print()
