#!/usr/bin/env python3
"""Vulkan Tutorial 翻译工程的工具：页面清单、准备、收尾、进度。

转换、分块、生成、校验都调用 webpage-translator skill 自己的脚本，这里只负责批量处理、
路径和进度统计。一律用隔离模式运行（脚本所在目录不会进 sys.path）：

    python -I -X utf8 vt.py <命令> [参数]

命令：
    inventory             由 _shared/nav.json 生成 pages.json（保留已有的中文标题等字段）
    crawl-list [组名]     列出还没抓取的页面地址（JSON 数组），交给浏览器逐页抓取
    prepare <页面id>      转换、核对、写 meta.json、dump、freeze、预检
                          --force 重新转换；--remap 用于转换结果变了的页面：按原文把旧译文对到新的块号上
    prepare-all [组名]    对所有已抓取但还没完成翻译的页面执行 prepare
    verify <页面id>       只重做核对（生成页面里的原文 vs 抓到的原文；source.md 的顺序 vs 原文）
    rehearse <页面id>     不动页面目录试转换，比较现在的 source.md 和重新转换的结果
    scan-lists [组名]     全站扫一遍：哪些页面有需要拆开的列表
    finish <页面id>       刷新术语表、build、check，通过后写 work/.done
    fill <页面id> <json>  补上或替换个别块的译文（{"b015": "译文"}），然后 finish
    qa-terms [组名]       已完成页面的译文里和全站术语表不一致的地方
    zh-sub <json>         对已完成页面的译文做统一替换（{"subs": [["正则", "替换", "可选的原文正则"]], "pages": […]}）
    add-terms <json>      往全站术语表里加词（{"terms": [["English", "中文"]]}），已有的不覆盖
    set-terms <json>      改写术语表里已有词条的译法或显示与否（格式同上，第三个元素 0 表示不显示），已有的会覆盖
    extras [组名]         各页 glossary_extra.json 里术语表还没有的词，汇总成 json（--out），筛过后交给 add-terms
    qa-nav [组名]         指向其他页面的链接文字（上一页 / 下一页）和目标页标题的译文不一致的地方；--fix 改成目标页的标题
    qa-dup [组名]         译文里“X（X）”这种括号内外重复的写法（替换术语后的残留），只列出来
    refresh [组名]        把已完成页面按当前术语表重建一遍
    status [--write]      打印进度；--write 同时重写 PROGRESS.md、总目录 index.html 和侧边栏的数据 _shared/site-nav-data.js
    set-titles <json>     把 {页面id: 中文标题} 合并进 pages.json
    scan-license [组名]   在抓到的页面里找许可证声明，逐条列出
    media-list [--all]    页面里引用的图片原地址（JSON 数组，默认只列还没下载的），交给浏览器里的脚本取回
    media-status          图片本地化的进度：已下载多少、多少页面还链接原网站
    attachment-list [--all]  页面里链接的附件原地址（示例代码、着色器源文件等，JSON 数组，默认只列还没取回的）
    attachment-status     附件本地化的进度
    check-links [组名]    成品页面里指向本地图片、附件、侧栏样式和脚本的相对地址是不是都存在（不用开浏览器）

页面 id 就是站点里的相对路径，例如 03_Drawing_a_triangle/00_Setup/00_Base_code。
"""
import argparse
import glob
import hashlib
import html
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, '_raw')
SHARED = os.path.join(ROOT, '_shared')
SKILL = os.environ.get('WEBPAGE_TRANSLATOR_SKILL') or os.path.join(os.path.expanduser('~'), '.agents', 'skills', 'webpage-translator')
BUILD = os.path.join(SKILL, 'scripts', 'build.py')
HTML2MD = os.path.join(SKILL, 'scripts', 'html_to_md.py')
BASE = 'https://docs.vulkan.org/tutorial/latest/'
ID_RE = re.compile(r'\A[A-Za-z0-9_][A-Za-z0-9_./-]*\Z')
BLOCK_RE = re.compile(r'\Ab(\d+)\s+(\S+)')
NO_TEXT = '[no text: nothing to translate]'      # build.py dump 给没有文字的块（如无字图注）放的标记
CALLOUT_RE = re.compile(r'\A\(\d+\)\Z')
PATH_ALT = re.compile(r'[\w./\\-]+\.(?:png|jpe?g|gif|svgz?|webp|bmp|avif|tiff?)\Z', re.I)
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
BLOCK_TAGS = {'p', 'div', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'pre', 'table', 'thead', 'tbody', 'tr', 'td', 'th',
              'blockquote', 'figure', 'figcaption', 'aside', 'br', 'section', 'article', 'dt', 'dd', 'dl', 'hr', 'details', 'summary'}
# html_to_md.py 用这两条正则判断哪些元素是站点杂物；复制过来只是为了预判它会删什么（见 Sanitizer）
UNLIKELY = re.compile(r'(?<![a-z])ads?(?![a-z])|-ad-|advert|banner|sponsor|promo|cookie|consent|gdpr|newsletter|subscribe|sidebar|'
                      r'widget|share|social|popup|modal|(?<![a-z])toc(?![a-z])|table-of-contents|breadcrumb|pagination|navigat|'
                      r'prev-?next|post-nav|pager|related|recommend|comment|menu|hidden|signin|sign-in|signup|login|rating|toolbar|'
                      r'skip-link|screen-reader|sr-only|visually-hidden|print-only|js-only|author-(?:box|bio|info|card|details)|'
                      r'(?:post|entry|article)-meta|(?:post|entry)-tags|tag-list|cat-?links|(?<![a-z])edit(?:-|$)', re.I)
HREF_HASH_URL = re.compile(r'href="#https?://')

CC = 'https://creativecommons.org/licenses/by-sa/4.0/'
APACHE = 'https://www.apache.org/licenses/LICENSE-2.0'
# 作者和许可证取自站点自己的声明：Introduction 页的 Attribution、License 两节。
GROUPS = [
    dict(key='basic', prefix=None, en='Khronos Vulkan Tutorial', zh='基础教程',
         author='Alexander Overvoorde / Khronos', author_url='https://vulkan-tutorial.com/', license='CC BY-SA 4.0', license_url=CC),
    dict(key='rt', prefix='courses/18_Ray_tracing/', en='Ray Tracing', zh='光线追踪课程',
         author='Arm Limited', author_url='', license='CC BY-SA 4.0', license_url=CC),
    dict(key='siggraph2026', prefix='courses/siggraph2026_vk_tutorial/', en='How to write a Vulkan application in 2026', zh='SIGGRAPH 2026 课程',
         author='Arm Limited', author_url='', license='CC BY-SA 4.0', license_url=CC),
    dict(key='engine', prefix='Building_a_Simple_Engine/', en='Building a Simple Engine', zh='构建简单的引擎',
         author='Holochip Corporation', author_url='', license='Apache-2.0', license_url=APACHE),
    dict(key='ai', prefix='AI_Assisted_Vulkan/', en='AI-Assisted Vulkan Development', zh='AI 辅助的 Vulkan 开发',
         author='Holochip Corporation', author_url='', license='Apache-2.0', license_url=APACHE),
    dict(key='compute', prefix='Advanced_Vulkan_Compute/', en='Advanced Vulkan Compute', zh='Vulkan 计算进阶',
         author='Holochip Corporation', author_url='', license='Apache-2.0', license_url=APACHE),
    dict(key='sync', prefix='Synchronization/', en='Synchronization 2', zh='同步 2',
         author='Holochip Corporation', author_url='', license='Apache-2.0', license_url=APACHE),
    dict(key='gltf', prefix='Advanced_glTF/', en='Advanced glTF: High-Performance Character Pipelines', zh='glTF 进阶：高性能角色管线',
         author='Holochip Corporation', author_url='', license='Apache-2.0', license_url=APACHE),
    dict(key='ml', prefix='ML_Inference/', en='Machine Learning Inference', zh='机器学习推理',
         author='Holochip Corporation', author_url='', license='Apache-2.0', license_url=APACHE),
    dict(key='openxr', prefix='OpenXR_Vulkan_Spatial_Computing/', en='OpenXR and Vulkan 1.3 Spatial Computing', zh='OpenXR 与 Vulkan 1.3 空间计算',
         author='Holochip Corporation', author_url='', license='Apache-2.0', license_url=APACHE),
]
STATE = {'none': '未抓取', 'raw': '已抓取', 'ready': '已准备', 'part': '翻译中', 'done': '完成'}


# ---------------------------------------------------------------- 小工具

def now():
    return time.strftime('%Y-%m-%d %H:%M:%S')


def fail(msg, code=1):
    print('ERROR: ' + msg)
    sys.exit(code)


def norm_id(pid):
    pid = pid.replace('\\', '/').strip('/')
    if not ID_RE.match(pid) or '..' in pid.split('/'):
        fail('bad page id: %r' % pid)
    return pid


def page_dir(pid): return os.path.join(ROOT, *pid.split('/'))
def raw_dir(pid): return os.path.join(RAW, *pid.split('/'))
def work_dir(pid): return os.path.join(page_dir(pid), 'work')
def page_url(pid): return BASE + pid + '.html'


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save_text(path, text):
    tmp = path + '.part'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    os.replace(tmp, path)


def save_json(path, obj):
    save_text(path, json.dumps(obj, ensure_ascii=False, indent=1) + '\n')


def run(script, args):
    p = subprocess.run([sys.executable, '-I', '-X', 'utf8', script] + args, capture_output=True)
    return p.returncode, p.stdout.decode('utf-8', 'replace'), p.stderr.decode('utf-8', 'replace')


def group_of(pid):
    for g in GROUPS:
        if g['prefix'] and pid.startswith(g['prefix']):
            return g['key']
    return 'basic'


def group_info(key):
    for g in GROUPS:
        if g['key'] == key:
            return g
    fail('unknown group: %s' % key)


def load_pages():
    data = load_json(os.path.join(ROOT, 'pages.json'))
    if not data or not data.get('pages'):
        fail('pages.json not found; run: vt.py inventory')
    return data


def find_page(pid):
    for p in load_pages()['pages']:
        if p['id'] == pid:
            return p
    fail('page not in pages.json: %s' % pid)


def blocks_of(pid):
    """blocks.txt -> [(id, type)], [] if not dumped yet."""
    path = os.path.join(work_dir(pid), 'blocks.txt')
    out = []
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            for line in f:
                m = BLOCK_RE.match(line)
                if m:
                    out.append((m.group(1), m.group(2)))
    return out


def state_of(pid):
    if os.path.exists(os.path.join(work_dir(pid), '.done')):
        return 'done'
    if glob.glob(os.path.join(work_dir(pid), 'zh', '*.txt')):
        return 'part'
    if os.path.exists(os.path.join(work_dir(pid), 'zh', '.source')):
        return 'ready'
    if os.path.exists(os.path.join(raw_dir(pid), 'article.html')):
        return 'raw'
    return 'none'


def prepare_chars(pid):
    d = load_json(os.path.join(work_dir(pid), '.prepare.json')) or {}
    return int(d.get('translate_chars') or 0)


# ---------------------------------------------------------------- 清单与抓取

def cmd_inventory(args):
    nav = load_json(os.path.join(SHARED, 'nav.json'))
    if not nav:
        fail('_shared/nav.json not found; save the navigation tree from the browser first')
    path = os.path.join(ROOT, 'pages.json')
    old = {p['id']: p for p in (load_json(path, {}) or {}).get('pages', [])}
    seen, pages = set(), []
    for n in nav['nodes']:
        pid = n.get('href')
        if not pid or pid in seen:
            continue
        seen.add(pid)
        page = {'id': pid, 'group': group_of(pid), 'section': n.get('ancestors') or [], 'label': n['label']}
        prev = old.get(pid)
        if prev:
            for k in ('title_en', 'title_zh', 'license', 'note'):
                if k in prev:
                    page[k] = prev[k]
        pages.append(page)
    data = {'site': 'Khronos Vulkan® Tutorial', 'source_base': BASE, 'updated': now(),
            'groups': [{k: v for k, v in g.items()} for g in GROUPS], 'pages': pages}
    save_json(path, data)
    print('pages.json: %d pages' % len(pages))
    for g in GROUPS:
        n = sum(1 for p in pages if p['group'] == g['key'])
        print('  %-12s %4d  %s' % (g['key'], n, g['zh']))


def cmd_crawl_list(args):
    want = args.group.split(',') if args.group else None
    urls = [page_url(p['id']) for p in load_pages()['pages']
            if (want is None or p['group'] in want) and not os.path.exists(os.path.join(raw_dir(p['id']), 'article.html'))]
    print(json.dumps(urls))


# ---------------------------------------------------------------- 预处理：交给 skill 的转换脚本之前

class Sanitizer(HTMLParser):
    """把抓到的 HTML 原样重新输出，只做三处改动（原因见 convert_with_skill）：

    1. class 里的 hljs-comment 改成 hljs-cmt；
    2. 提示块（div.admonitionblock）里那张 role="presentation" 的排版表拆掉：图标格整个删除，正文格只留内容；
    3. 代码块后面的工具条（div.source-toolbox：语言标签 + 复制按钮）整个删除，生成页面自带代码栏；
    4. 正文里 class / id 命中 html_to_md.py 的 UNLIKELY 正则的元素（例如 id="_navigation" 的章节标题），
       在开头放一个没有地址的 <img data-vt-keep>。转换脚本只删除“不含 pre / table / img 的短元素”，
       有了这个空图片它就会把该元素留下来；空图片本身不会进入输出。页内目录（toc）不保护。
    其余的标签、属性、实体、空白都按原样写出。
    """

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out = []
        self.stack = []          # [tag, classes, 是否写出了开始标签]
        self.skip = 0            # >0：正在跳过一个整体删除的子树
        self.in_article = 0
        self.toc_depth = 0       # >0：位于页内目录容器之内，里面的元素不保护
        self.stats = Counter()

    def _layout(self):
        """当前是否位于 admonitionblock 里直接套着的 table / tbody / tr 之内。"""
        for rec in reversed(self.stack):
            if rec[0] in ('table', 'tbody', 'tr'):
                continue
            return rec[0] == 'div' and 'admonitionblock' in rec[1]
        return False

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text() or ''
        if 'hljs-comment' in raw:
            raw = raw.replace('hljs-comment', 'hljs-cmt')
        if HREF_HASH_URL.search(raw):      # 上游把外链写成了 #https://…（页内锚点的写法，点开是坏链）：去掉多出来的 #
            raw = raw.replace('href="#http', 'href="http')
            self.stats['links un-broken'] += 1
        d = dict(attrs)
        classes = (d.get('class') or '').split()
        emit = True
        if self.skip:
            self.skip += 1
            emit = False
        elif self._layout():
            if tag == 'td' and 'icon' in classes:
                self.skip = 1
                self.stats['admonition icons dropped'] += 1
                emit = False
            elif tag in ('table', 'tbody', 'tr') or (tag == 'td' and 'content' in classes):
                emit = False
                if tag == 'td':
                    self.stats['admonition bodies unwrapped'] += 1
        elif tag == 'div' and 'source-toolbox' in classes:
            self.skip = 1               # 代码块旁的工具条（语言标签 + 复制按钮）：生成页面自带代码栏
            self.stats['code toolboxes dropped'] += 1
            emit = False
        if tag == 'article':
            self.in_article += 1
        is_toc = tag not in VOID and ('toc' in classes or d.get('id') == 'toc')
        keep = False
        if (emit and not self.skip and tag not in VOID and self.in_article and not self.toc_depth
                and 'toc' not in classes and d.get('id') != 'toc'):
            m = UNLIKELY.search(' '.join(classes) + ' ' + (d.get('id') or ''))
            if m:
                keep = True
                self.stats['kept ' + m.group(0).lower()] += 1
        if tag not in VOID:
            self.stack.append([tag, classes, emit, is_toc])
            if is_toc:
                self.toc_depth += 1
        if emit and not self.skip:
            self.out.append(raw + ('<img data-vt-keep="1">' if keep else ''))

    def handle_startendtag(self, tag, attrs):
        raw = self.get_starttag_text() or ''
        if not self.skip:
            self.out.append(raw.replace('hljs-comment', 'hljs-cmt'))

    def handle_endtag(self, tag):
        if tag == 'article' and self.in_article:
            self.in_article -= 1
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for rec in reversed(self.stack[i:]):
                    if rec[3]:
                        self.toc_depth -= 1
                    if self.skip:
                        self.skip -= 1
                    elif rec[2]:
                        self.out.append('</%s>' % rec[0])
                del self.stack[i:]
                return
        if not self.skip:
            self.out.append('</%s>' % tag)

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

    def handle_entityref(self, name):
        if not self.skip:
            self.out.append('&%s;' % name)

    def handle_charref(self, name):
        if not self.skip:
            self.out.append('&%s;' % name)

    def handle_comment(self, data):
        if not self.skip:
            self.out.append('<!--%s-->' % data)

    def handle_decl(self, decl):
        self.out.append('<!%s>' % decl)

    def unknown_decl(self, data):
        self.out.append('<![%s]>' % data)

    def handle_pi(self, data):
        self.out.append('<?%s>' % data)


# ---------------------------------------------------------------- 预处理第二步：列表项里的代码块

class N:
    """极简 DOM 节点：标签、属性、原始的开始标签文本、子节点（N 或 str）。只为拆列表和核对顺序用。"""

    def __init__(self, tag, attrs=None, raw=''):
        self.tag, self.attrs, self.raw, self.kids, self.parent = tag, dict(attrs or {}), raw, [], None

    def classes(self):
        return set((self.attrs.get('class') or '').split())

    def add(self, kid):
        if isinstance(kid, N):
            kid.parent = self
        self.kids.append(kid)
        return kid

    def elems(self, *tags):
        return [k for k in self.kids if isinstance(k, N) and (not tags or k.tag in tags)]

    def text(self):
        return ''.join('\n' if isinstance(k, N) and k.tag == 'br' else k if isinstance(k, str) else k.text() for k in self.kids)


class TreeBuilder(HTMLParser):
    """把 HTML 文本解析成 N 树。实体、注释原样保留成文本，重新输出时不丢东西。"""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.root = N('#root')
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = self.cur.add(N(tag, attrs, self.get_starttag_text() or ''))
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.cur = self.cur.parent

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.add(data)

    def handle_entityref(self, name):
        self.cur.add('&%s;' % name)

    def handle_charref(self, name):
        self.cur.add('&#%s;' % name)

    def handle_comment(self, data):
        self.cur.add('<!--%s-->' % data)

    def handle_decl(self, decl):
        self.cur.add('<!%s>' % decl)

    def unknown_decl(self, data):
        self.cur.add('<![%s]>' % data)

    def handle_pi(self, data):
        self.cur.add('<?%s>' % data)


def parse_tree(text):
    p = TreeBuilder()
    p.feed(text)
    p.close()
    return p.root


def serialize(n):
    if isinstance(n, str):
        return n
    if n.tag == '#root':
        return ''.join(serialize(k) for k in n.kids)
    if not n.raw:          # 新建的节点：由属性写出开始标签
        n.raw = '<%s%s>' % (n.tag, ''.join(' %s="%s"' % (k, html.escape(v, quote=True)) for k, v in n.attrs.items()))
    if n.tag in VOID:
        return n.raw
    return n.raw + ''.join(serialize(k) for k in n.kids) + '</%s>' % n.tag


LIST_CLASSES = {'ulist', 'olist'}


def is_unit(n):
    """一个列表单元：div.ulist / div.olist 包着的 ol / ul，或者没有这层包装的 ol / ul。"""
    return isinstance(n, N) and (n.tag in ('ul', 'ol') or (n.tag == 'div' and bool(n.classes() & LIST_CLASSES)))


def list_of(unit):
    if unit.tag in ('ul', 'ol'):
        return unit
    return next((c for c in unit.elems('ul', 'ol')), None)


def hoisted(n):
    """n 里有没有 html_to_md.py 的 list_md 会攒到整个列表后面才输出的内容：pre、table、blockquote、figure、
    提示块，以及自己需要拆的嵌套列表。普通的嵌套列表不算，它们会缩进着原样输出。"""
    if not isinstance(n, N):
        return False
    if is_unit(n):
        lst = list_of(n)
        return lst is not None and list_needs_split(lst)
    if n.tag in ('pre', 'table', 'blockquote', 'figure') or 'admonitionblock' in n.classes():
        return True
    return any(hoisted(c) for c in n.kids)


def list_needs_split(lst):
    return lst is not None and any(hoisted(c) for li in lst.elems('li') for c in li.kids)


def is_paragraph(n):
    return isinstance(n, N) and (n.tag == 'p' or (n.tag == 'div' and 'paragraph' in n.classes()))


def shell(unit, num):
    """同一个列表的空壳（保留 class 等属性）；有序列表写上 start，拆开后编号续得上。"""
    s = N(unit.tag, unit.attrs)
    if unit.tag not in ('ul', 'ol'):
        lst = list_of(unit)
        s.add(N(lst.tag, lst.attrs))
    lst = list_of(s)
    if lst is not None and lst.tag == 'ol':
        lst.attrs['start'] = str(num)
    return s


def li_groups(li):
    """列表项的内容分组：开头部分（第一个段落和它前面的内容、普通嵌套列表）成为一个新的 li；之后每个段落、
    代码块、嵌套列表各成一组，按原顺序提出来。-> [(是不是开头, 节点)]"""
    lead, rest, para = N('li'), [], False
    for k in li.kids:
        if not rest and not hoisted(k) and not (is_paragraph(k) and para):
            lead.add(k)
            para = para or is_paragraph(k)
        elif isinstance(k, str) and not k.strip():
            continue
        else:
            rest.append(k)
    out = [(True, lead)] if lead.text().strip() else []
    for k in rest:
        if isinstance(k, str) or not (is_paragraph(k) or is_unit(k) or hoisted(k)):
            d = N('div', {'class': 'paragraph'})
            d.add(N('p')).add(k)
            k = d
        out.append((False, k))
    return out


def fix_inside(li):
    """列表项里面的嵌套列表单元：需要拆的先拆掉。拆出来的内容留在列表项里，随后由外层按顺序提出去。"""
    i = 0
    while i < len(li.kids):
        k = li.kids[i]
        if isinstance(k, N) and is_unit(k) and list_needs_split(list_of(k)):
            new = split_list(k)
            li.kids[i:i + 1] = new
            i += len(new)
            continue
        i += 1


def split_list(unit):
    """列表项里带代码块等内容的列表，按原文顺序拆成「列表片段、提出来的块」交替的序列。-> 节点列表"""
    lst = list_of(unit)
    try:
        num = int(lst.attrs.get('start') or 1)
    except ValueError:
        num = 1
    ordered = lst.tag == 'ol'
    out, part = [], None
    for li in lst.elems('li'):
        fix_inside(li)
        groups = li_groups(li)
        if all(lead for lead, _ in groups):
            part = part or shell(unit, num)
            list_of(part).add(li)
        else:
            for lead, node in groups:
                if lead:
                    part = part or shell(unit, num)
                    list_of(part).add(node)
                    continue
                if part is not None:
                    out += [part, '\n']
                    part = None
                out += [node, '\n']
        if ordered:
            num += 1
    if part is not None:
        out.append(part)
    return out


def fix_lists(root):
    """拆开所有需要拆的列表（外层的列表单元先于它里面的列表处理）。-> 拆过的列表数"""
    count = [0]

    def walk(node):
        i = 0
        while i < len(node.kids):
            k = node.kids[i]
            if isinstance(k, N):
                if is_unit(k) and list_needs_split(list_of(k)):
                    new = split_list(k)
                    node.kids[i:i + 1] = new
                    count[0] += 1
                    i += len(new)
                    continue
                walk(k)
            i += 1
    walk(root)
    return count[0]


def all_nodes(root):
    stack = [root]
    while stack:
        n = stack.pop()
        for k in n.kids:
            if isinstance(k, N):
                yield k
                stack.append(k)


def unwrap_content(kids):
    """去掉没有含义的包装层（div.content）。"""
    out = []
    for k in kids:
        if isinstance(k, N) and k.tag == 'div' and k.classes() <= {'content'}:
            out.extend(unwrap_content(k.kids))
        else:
            out.append(k)
    return out


def fix_dl(root):
    """定义列表（dl）：dt 不动，dd 换成它里面的各个块。html_to_md.py 遇到 dd 会把里面的段落、列表并成一行。-> 改过的 dd 数"""
    count = 0
    for dl in [n for n in all_nodes(root) if n.tag == 'dl']:
        kids = []
        for k in dl.kids:
            if isinstance(k, N) and k.tag == 'dd':
                count += 1
                kids.extend(unwrap_content(k.kids))
            else:
                kids.append(k)
        dl.kids = kids
    return count


# ---------------------------------------------------------------- 预处理第三步：公式

# MathJax 把公式渲染成 <svg role="img" aria-label="LaTeX 源码">…</svg>，html_to_md.py 会把 svg 整个丢掉
# （机器学习等课程里 29 个页面、259 个公式就这样没了；图形里没有文字，逐词核对看不出来）。
# 预处理时把公式换成写成行内代码的占位符 ⟦LaTeX 源码⟧：译者照抄，核对时不算正文；
# build.py 的 build、check 照常对着占位符文本，之后 restore_math() 再把它换回公式图形。
MATH_OPEN, MATH_CLOSE = '\u27e6', '\u27e7'
MATH_TOKEN = re.compile(r'<code>%s(.*?)%s</code>' % (MATH_OPEN, MATH_CLOSE), re.S)      # 生成页面里的占位符（括号里是源码）
MATH_IN_MD = re.compile(r'`%s[^`]*%s`' % (MATH_OPEN, MATH_CLOSE))                         # source.md 里的占位符
MATH_FILE = os.path.join('zh', '00_formula.txt')                                           # 独占一行的公式：工具自动照抄的译文


def doc_order(node):
    """子树里的元素，按文档顺序。"""
    for k in node.kids:
        if isinstance(k, N):
            yield k
            yield from doc_order(k)


def fix_math(root):
    """把公式换成占位符。行内公式（span.steminline）换成 <code>⟦…⟧</code>；独占一行的公式（div.stemblock）
    换成一个只含占位符的段落。-> [{tex, svg, mode}]，svg 是原样保留的公式标记，mode 是 inline 或 display"""
    out = []
    for svg in [n for n in doc_order(root) if n.tag == 'svg' and n.attrs.get('role') == 'img']:
        inside = svg.parent
        while inside is not None and inside.tag != 'svg':
            inside = inside.parent
        if inside is not None:
            continue                          # 嵌在另一个公式图形里面的 svg：随外层一起处理
        label = html.unescape(svg.attrs.get('aria-label') or '').strip()
        box = svg.parent                     # steminline：svg 的直接父元素；stemblock：中间还隔着一层 div.content
        while box is not None and box.tag != '#root' and not (box.classes() & {'steminline', 'stemblock'}):
            box = box.parent
        if not label or box is None or box.parent is None:
            fail('formula without aria-label or without a stem wrapper: %s' % serialize(svg)[:120])
        display = 'stemblock' in box.classes()
        code = N('code')
        code.add(MATH_OPEN + html.escape(label, quote=False) + MATH_CLOSE)
        if display:
            new = N('p')
            new.add(code)
        else:
            # 行内公式：占位符放进 span 里原来的位置，再把 span 拆掉，前后的空白照旧
            kids = svg.parent.kids
            kids[kids.index(svg)] = code
            new = None
        kids = box.parent.kids
        if display:
            kids[kids.index(box)] = new
        else:
            at = kids.index(box)
            kids[at:at + 1] = box.kids
        out.append({'tex': label, 'svg': serialize(svg), 'mode': 'display' if display else 'inline'})
    return out


def is_math_block(text):
    """只含一段行内代码的块（独占一行的公式、只有文件名或只有一段代码的段落）：译文就是原样，不用翻。"""
    return bool(text.strip()) and not strip_code_spans(text).strip()


def auto_fill_formulas(pid):
    """把还没译文的“只含行内代码的块”写进 work/zh/00_formula.txt（这个文件由工具管理，整份重写）。
    -> 写入的块数"""
    zh = os.path.join(work_dir(pid), 'zh')
    os.makedirs(zh, exist_ok=True)
    have = set()
    for path in glob.glob(os.path.join(zh, '*.txt')):
        if os.path.basename(path) != os.path.basename(MATH_FILE):
            have.update(ZH_ENTRY.findall(open(path, encoding='utf-8').read()))
    items = [(bid, txt) for bid, _, txt in read_blocks(pid) if is_math_block(txt) and bid not in have]
    path = os.path.join(work_dir(pid), MATH_FILE)
    if not items:
        if os.path.exists(path):
            os.remove(path)
        return 0
    text = ['# 只含一段行内代码的块（独占一行的公式、只有文件名或只有一段代码的段落）：由 vt.py finish 自动照抄原文，不要手动修改这个文件', '']
    for bid, txt in items:
        text += ['@@ ' + bid, txt, '']
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(text))
    return len(items)


def restore_math(pid, built):
    """把生成页面里的公式占位符 <code>⟦…⟧</code> 换回公式图形（prepare 时存在 work/math.json 里）。
    独占一行的公式居中显示。要在 build.py 的 check 之后做：check 比对的是页面里的占位符文本。
    -> 换回了几个；没换掉的（math.json 里找不到同样的源码）会留在页面上，由调用方报错"""
    math = load_json(os.path.join(work_dir(pid), 'math.json')) or []
    if not math:
        return 0, 0
    svg, mode = {}, {}
    for m in math:
        svg.setdefault(m['tex'], m['svg'])
        mode.setdefault(m['tex'], m['mode'])
    with open(built, encoding='utf-8') as f:
        page = f.read()

    def sub(m):
        tex = html.unescape(m.group(1))
        if tex not in svg:
            return m.group(0)
        if mode[tex] == 'display':
            return '<span class="vt-math" style="display:block;text-align:center;padding:.4rem 0;overflow-x:auto">%s</span>' % svg[tex]
        return '<span class="vt-math">%s</span>' % svg[tex]

    page, n = MATH_TOKEN.subn(sub, page)
    if n:
        with open(built, 'w', encoding='utf-8', newline='\n') as f:
            f.write(page)
    return n, page.count(MATH_OPEN)


# ---------------------------------------------------------------- 图片：下载到本地之后

# 成品页面里的图片原本直接链接 docs.vulkan.org。receiver.py 的 /media 接口把经浏览器取回的图片写到
# _media/<地址哈希>/<文件名>（每张图片一个目录），并登记到 _media/manifest.json；这里在生成页面之后
# 把已下载的图片改成相对路径。source.md、blocks.txt 不动，所以译文不受影响；核对时把相对路径换回原地址比。
MEDIA_DIR = os.path.join(ROOT, '_media')
MEDIA_LOCAL = re.compile(r'\A(?:\.\./)+(_media/[^/]+/[^/]+)\Z')      # 成品页面里的本地图片路径（去掉前面的 ../）
IMG_TAG = re.compile(r'<img\b[^>]*>')
IMG_SRC = re.compile(r'\ssrc="([^"]*)"')
IMG_SRC_MD = re.compile(r'!\[[^\]]*\]\(([^)\s]+)')
_MEDIA_CACHE = {}


def store_manifest(store_dir, cache):
    """<目录>/manifest.json -> {原地址: {path, bytes, sha256, type}}；另有 errors: {原地址: 说明}。按文件的修改时间缓存。"""
    path = os.path.join(store_dir, 'manifest.json')
    try:
        stamp = os.path.getmtime(path)
    except OSError:
        return {}
    if cache.get('stamp') != stamp:
        cache.update(stamp=stamp, data=load_json(path) or {})
    return cache['data']


def store_local_paths(store_dir, cache):
    """{成品里的相对路径（不含 ../）: 原地址}。"""
    return {info['path'].replace(os.sep, '/'): url for url, info in store_manifest(store_dir, cache).items()
            if isinstance(info, dict) and info.get('path')}


def media_manifest():
    """_media/manifest.json -> {原地址: {path, bytes, sha256, type}}；另有 errors: {原地址: 说明}。"""
    return store_manifest(MEDIA_DIR, _MEDIA_CACHE)


def media_local_paths():
    """{成品里的相对路径（不含 ../）: 原地址}。"""
    return store_local_paths(MEDIA_DIR, _MEDIA_CACHE)


def page_images(pid):
    """本页引用的图片的原地址，按出现顺序去重（取自 source.md 里的 ![说明](地址)）。"""
    path = os.path.join(work_dir(pid), 'source.md')
    if not os.path.exists(path):
        return []
    out = []
    for u in IMG_SRC_MD.findall(read_source(pid)):
        if u not in out:
            out.append(u)
    return out


def all_images():
    """全部页面的图片原地址 -> [页面id]（source.md 里的；还没转换的页面取抓到的 HTML 里的 <img src>）。"""
    out = {}
    for p in load_pages()['pages']:
        urls = page_images(p['id'])
        if not urls:
            path = os.path.join(raw_dir(p['id']), 'article.html')
            if os.path.exists(path):
                with open(path, encoding='utf-8') as f:
                    urls = list(dict.fromkeys(urljoin(page_url(p['id']), html.unescape(u)) for u in re.findall(r'<img\b[^>]*\ssrc="([^"]*)"', f.read())))
        for u in urls:
            out.setdefault(u, []).append(p['id'])
    return out


def media_original(src):
    """成品页面里写的如果是本地图片路径，返回它的原地址；否则返回空串。"""
    m = MEDIA_LOCAL.match(src)
    return media_local_paths().get(m.group(1), '') if m else ''


def localize_refs(pid, built, urls, paths, tag_re, attr_re):
    """把生成页面里已经取回到本地的资源地址（urls 是本页引用的原地址，paths 是 {原地址: 成品里的相对路径}）改成带 ../ 的相对路径，
    页面离线打开时资源也在。和 restore_math 一样要放在 build.py 的 check 之后。-> (改成本地的个数, 仍链接原网站的个数)"""
    if not urls or not os.path.exists(built):
        return 0, 0
    prefix = '../' * (pid.count('/') + 1)
    local = {url: prefix + rel for rel, url in paths.items()}
    wanted = set(urls)
    with open(built, encoding='utf-8') as f:
        page = f.read()
    n = [0, 0]

    def sub(m):
        tag = m.group(0)
        ref = attr_re.search(tag)
        if not ref:
            return tag
        url = html.unescape(ref.group(1))
        if url not in wanted:
            return tag
        target = local.get(url)
        if not target:
            n[1] += 1
            return tag
        n[0] += 1
        return tag[:ref.start(1)] + html.escape(target, quote=True) + tag[ref.end(1):]

    page = tag_re.sub(sub, page)
    if n[0]:
        with open(built, 'w', encoding='utf-8', newline='\n') as f:
            f.write(page)
    return tuple(n)


def localize_media(pid, built):
    """把生成页面里已经下载到本地的图片改成相对路径。-> (改成本地的图片数, 仍链接原网站的图片数)"""
    return localize_refs(pid, built, page_images(pid), media_local_paths(), IMG_TAG, IMG_SRC)


# 示例代码、着色器源文件的下载链接（原文的 _attachments/ 目录）同理：receiver.py 的 /attachment 接口把经浏览器取回的文件
# 写到 _attachments/<地址哈希>/<文件名>（每个文件一个目录），登记到 _attachments/manifest.json；这里把成品里的链接改成相对路径，
# 核对时再换回原地址比。取回的文件是不可信数据，只存放。
ATTACH_DIR = os.path.join(ROOT, '_attachments')
ATTACH_BASE = BASE + '_attachments/'
ATTACH_LOCAL = re.compile(r'\A(?:\.\./)+(_attachments/[^/]+/[^/]+)\Z')
ATTACH_LINK_MD = re.compile(r'\]\((' + re.escape(ATTACH_BASE) + r'[^)\s]+)\)')
A_TAG = re.compile(r'<a\b[^>]*>')
A_HREF = re.compile(r'\shref="([^"]*)"')
_ATTACHMENT_CACHE = {}


def page_attachments(pid):
    """本页链接的附件原地址，按出现顺序去重（取自 source.md 里的链接）；指向 _attachments/ 目录本身的链接不算。"""
    if not os.path.exists(os.path.join(work_dir(pid), 'source.md')):
        return []
    out = []
    for u in ATTACH_LINK_MD.findall(read_source(pid)):
        if u != ATTACH_BASE and u not in out:
            out.append(u)
    return out


def all_attachments():
    """全部页面链接的附件原地址 -> [页面id]。"""
    out = {}
    for p in load_pages()['pages']:
        for u in page_attachments(p['id']):
            out.setdefault(u, []).append(p['id'])
    return out


def attachment_manifest():
    return store_manifest(ATTACH_DIR, _ATTACHMENT_CACHE)


def attachment_local_paths():
    return store_local_paths(ATTACH_DIR, _ATTACHMENT_CACHE)


def attachment_original(href):
    """成品页面里写的如果是本地附件路径，返回它的原地址；否则返回空串。"""
    m = ATTACH_LOCAL.match(href)
    return attachment_local_paths().get(m.group(1), '') if m else ''


def localize_attachments(pid, built):
    """把生成页面里已经取回到本地的附件链接改成相对路径。-> (改成本地的个数, 仍链接原网站的个数)"""
    return localize_refs(pid, built, page_attachments(pid), attachment_local_paths(), A_TAG, A_HREF)


def cmd_attachment_list(args):
    """还没取回的附件原地址（JSON 数组），交给浏览器里的脚本逐个取回；--all 列出全部。"""
    have = attachment_manifest()
    print(json.dumps([u for u in sorted(all_attachments())
                      if args.all or not (isinstance(have.get(u), dict) and have[u].get('path'))], ensure_ascii=False))


def cmd_attachment_status(args):
    """附件本地化的进度：多少个已取回、多少个还链接原网站、取回时出错的有哪些。"""
    have = attachment_manifest()
    errors = have.get('errors') if isinstance(have.get('errors'), dict) else {}
    atts = all_attachments()
    got = [u for u in atts if isinstance(have.get(u), dict) and have[u].get('path')]
    missing = [u for u in atts if u not in got and u not in errors]
    pages = [p for p in load_pages()['pages'] if page_attachments(p['id'])]
    full = sum(1 for p in pages if all(u in got for u in page_attachments(p['id'])))
    size = sum(int(have[u].get('bytes') or 0) for u in got)
    print('attachments: %d files linked on %d pages | downloaded %d (%.1f MB) | missing %d | errors %d' % (
        len(atts), len(pages), len(got), size / 1048576, len(missing), len(errors)))
    print('pages: %d fully local, %d still linking the site' % (full, len(pages) - full))
    for u in missing[:int(args.max_rows)]:
        print('  missing  %s' % u)
    for u, e in list(errors.items())[:int(args.max_rows)]:
        print('  error    %s  %s' % (u, e))


LOCAL_REF = re.compile(r'\b(?:src|href)="((?:(?:\.\./|\./)[^"#?]+)|(?:_shared|_media|_attachments)/[^"#?]+)')     # 第二支给根目录的总目录页用


def cmd_check_links(args):
    """成品页面里指向本地文件的相对地址（改成本地的图片、附件，侧栏的样式和脚本）是不是都存在。不用开浏览器，收尾时跑一遍。"""
    want = args.group.split(',') if args.group else None
    targets = [('', ROOT)]                              # 先查根目录的总目录页
    targets += [(p['id'], page_dir(p['id'])) for p in load_pages()['pages']
                if not (want and p['group'] not in want) and state_of(p['id']) == 'done']
    pages = refs = bad = 0
    for pid, folder in targets:
        path = os.path.join(folder, 'index.html')
        if not os.path.exists(path):
            continue
        pages += 1
        with open(path, encoding='utf-8') as f:
            html = f.read()
        for m in LOCAL_REF.finditer(html):
            refs += 1
            target = os.path.normpath(os.path.join(folder, m.group(1)))
            if not os.path.exists(target):
                bad += 1
                print('BROKEN %s -> %s' % (pid or '(index.html)', m.group(1)))
    print('check-links: %d pages, %d local refs, %d broken' % (pages, refs, bad))
    sys.exit(1 if bad else 0)


def cmd_media_list(args):
    """还没下载的图片原地址（JSON 数组），交给浏览器里的脚本逐个取回；--all 列出全部。"""
    have = media_manifest()
    print(json.dumps([u for u in sorted(all_images()) if args.all or u not in have], ensure_ascii=False))


def cmd_media_status(args):
    """图片本地化的进度：多少张已下载、多少张还链接原网站、取回时出错的有哪些。"""
    have = media_manifest()
    errors = have.get('errors') if isinstance(have.get('errors'), dict) else {}
    images = all_images()
    got = [u for u in images if isinstance(have.get(u), dict) and have[u].get('path')]
    missing = [u for u in images if u not in got and u not in errors]
    pages = load_pages()['pages']
    full = partial = 0
    with_images = [p for p in pages if page_images(p['id'])]
    for p in with_images:
        urls = page_images(p['id'])
        n = sum(1 for u in urls if u in got)
        full += n == len(urls)
        partial += 0 < n < len(urls)
    size = sum(int(have[u].get('bytes') or 0) for u in got)
    print('media: %d images referenced on %d pages | downloaded %d (%.1f MB) | missing %d | errors %d' % (
        len(images), len(with_images), len(got), size / 1048576, len(missing), len(errors)))
    print('pages: %d fully local, %d partly local, %d still remote' % (full, partial, len(with_images) - full - partial))
    for u in missing[:int(args.max_rows)]:
        print('  missing  %s  [%s]' % (u, ', '.join(images[u][:3])))
    for u, e in list(errors.items())[:int(args.max_rows)]:
        print('  error    %s  %s' % (u, e))
    if isinstance(have.get('svg_active'), list) and have['svg_active']:
        print('  svg files with active content (script/handler/external reference): %d' % len(have['svg_active']))


def fix_stray_backticks(root):
    """上游把行内代码标记写重了：<code> 的内容以反引号开头，</code> 后面又多一个反引号
    （“<code>` 命令 </code>`”）。转换后是一段没有闭合的行内代码，build.py 的 check 解析原文块时直接报错。
    这里把这两处反引号去掉。-> 改过的个数"""
    count = 0
    for code in [n for n in doc_order(root) if n.tag == 'code' and n.kids and isinstance(n.kids[0], str)]:
        first = code.kids[0]
        m = re.match(r'`+\s?', first)
        parent = code.parent
        if not m or parent is None or code not in parent.kids:
            continue
        at = parent.kids.index(code)
        after = parent.kids[at + 1] if at + 1 < len(parent.kids) and isinstance(parent.kids[at + 1], str) else ''
        if not after.startswith('`'):
            continue                       # 后面没有多出来的反引号：不是这种笔误，不动
        parent.kids[at + 1] = after[1:]
        code.kids[0] = first[m.end():]
        if isinstance(code.kids[-1], str):
            code.kids[-1] = code.kids[-1].rstrip()     # 标记里的内容本来就不该带首尾空白
        count += 1
    return count


def article_of(root):
    return next((k for k in all_nodes(root) if k.tag == 'article'), None)


def article_h1(root):
    """article 直接子元素里第一个 h1 的文字；没有则返回空串。"""
    art = article_of(root)
    return '' if art is None else next((k.text().strip() for k in art.elems('h1')), '')


# ---------------------------------------------------------------- 转换之后：正文里的字面方括号和星号

# 下面两个函数照抄 skill 的 build.py（find_code_end、match_link），md_stray_positions 用它们模拟 build.py 的
# Inline 渲染：正文里没配对的 [ ] { } 和落单的 * 会让 build.py 报 “stray Markdown marker”。
MD_ESCAPABLE = set('\\`*_{}[]()#+-.!|<>~')


def md_find_code_end(s, i):
    j = i
    while j < len(s) and s[j] == '`':
        j += 1
    k = s.find('`' * (j - i), j)
    return k + (j - i) if k >= 0 else -1


def md_match_link(s, i):
    depth, j, n = 0, i, len(s)
    while j < n:
        ch = s[j]
        if ch == '`':
            e = md_find_code_end(s, j)
            if e < 0:
                return None
            j = e
            continue
        if ch == '[':
            depth += 1
        elif ch == ']':
            depth -= 1
            if depth == 0:
                break
        j += 1
    if j >= n or depth != 0 or not s.startswith('](', j):
        return None
    return j


def md_stray_positions(s, base=0):
    """build.py 的 Inline 渲染到哪些字符会报 stray Markdown marker：返回它们在 s 里的位置（递归进入链接文字、粗体、斜体）。"""
    out, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c == '\\' and i + 1 < n and s[i + 1] in MD_ESCAPABLE:
            i += 2
        elif c == '`':
            e = md_find_code_end(s, i)
            i = e if e > i else i + 1
        elif c == '!' and s.startswith('![', i) and md_match_link(s, i + 1) is not None:
            i = s.index(')', md_match_link(s, i + 1)) + 1
        elif c == '[':
            j = md_match_link(s, i)
            if j is None or s.find(')', j) < 0:
                out.append(base + i)
                i += 1
            else:
                out += md_stray_positions(s[i + 1:j], base + i + 1)
                i = s.find(')', j) + 1
        elif c == '<' and re.match(r'<(https?://[^\s>]+|mailto:[^\s>]+)>', s[i:]):
            i += re.match(r'<(https?://[^\s>]+|mailto:[^\s>]+)>', s[i:]).end()
        elif c == '<' and re.match(r'</?([a-zA-Z][a-zA-Z0-9-]*)\b[^>]*>', s[i:]):
            i += re.match(r'</?([a-zA-Z][a-zA-Z0-9-]*)\b[^>]*>', s[i:]).end()
        elif c == '{' and s.startswith('{{tn|', i) and s.find('}}', i) >= 0:
            e = s.find('}}', i)
            out += md_stray_positions(s[i + 5:e], base + i + 5)
            i = e + 2
        elif c == '*' and s.startswith('**', i):
            e = s.find('**', i + 2)
            if e > i + 2:
                out += md_stray_positions(s[i + 2:e], base + i + 2)
                i = e + 2
            else:
                out.append(base + i)
                i += 1
        elif c == '~' and s.startswith('~~', i) and s.find('~~', i + 2) > i + 2:
            e = s.find('~~', i + 2)
            out += md_stray_positions(s[i + 2:e], base + i + 2)
            i = e + 2
        elif c == '~':
            # 落单的 ~ 不是删除线：build.py 的 Inline 照字面输出，check 用的 plain() 却把它当标记剥掉，两边对不上
            out.append(base + i)
            i += 1
        elif c == '*':
            e = s.find('*', i + 1)
            while 0 <= e < n and s.startswith('**', e):
                e = s.find('*', e + 2)
            if i + 1 < e < n and not s[i + 1].isspace() and not s[e - 1].isspace():
                out += md_stray_positions(s[i + 1:e], base + i + 1)
                i = e + 1
            else:
                out.append(base + i)
                i += 1
        elif c in '*[]{}':
            out.append(base + i)
            i += 1
        else:
            i += 1
    return out


def md_fix_line(line):
    """把一行正文里会让 build.py 报错的字符转义掉。嵌套的粗体（****文字****）并成一层。"""
    for _ in range(10):
        new = re.sub(r'(?<!\*)\*{4}(?=\S)(.*?)(?<=\S)\*{4}(?!\*)', r'**\1**', line)
        if new == line:
            break
        line = new
    for _ in range(200):
        pos = md_stray_positions(line)
        if not pos:
            break
        line = line[:pos[0]] + '\\' + line[pos[0]:]
    return line


MD_HEADING = re.compile(r'^(#{1,6} .*?)( \{#[\w:-]+\})$')


def fix_source_md(path):
    """转换之后、分块之前：正文（代码块之外）里的字面 [ ] { } * 加上反斜杠转义。-> 改动的行数"""
    with open(path, encoding='utf-8') as f:
        text = f.read()
    out, in_code, n = [], False, 0
    for line in text.split('\n'):
        if line.startswith('```'):
            in_code = not in_code
        elif not in_code:
            m = MD_HEADING.match(line)         # 标题末尾的 {#锚点} 是标题语法，不是正文
            new = md_fix_line(m.group(1)) + m.group(2) if m else md_fix_line(line)
            n += new != line
            line = new
        out.append(line)
    if n:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(out))
    return n


def preprocess(raw_text, h1=''):
    """交给 skill 的转换脚本之前，对抓到的 HTML 的副本做的全部预处理。
    -> (处理后的 HTML, 统计, 语法树, 公式列表)；每一步做了什么见 Sanitizer、fix_math、fix_lists、fix_dl 和下面的注释。"""
    s = Sanitizer()
    s.feed(raw_text)
    s.close()
    root = parse_tree(''.join(s.out))
    math = fix_math(root)
    if math:
        s.stats['formulas kept'] = len(math)
    s.stats['stray backticks removed'] = fix_stray_backticks(root)
    if h1 and not article_h1(root):
        # article 里没有 h1 的页面：转换脚本会拿浏览器标签页的标题（“Untitled :: Vulkan Documentation Project”）
        # 充当 h1。这里用页面在站点导航里的名字补一个。
        art = article_of(root)
        if art is not None:
            node = N('h1', {'class': 'page'})
            node.add(h1)
            at = 1 if art.kids and isinstance(art.kids[0], str) and not art.kids[0].strip() else 0
            art.kids.insert(at, node)
            s.stats['h1 inserted'] += 1
    s.stats['lists split'] = fix_lists(root)
    s.stats['definition lists unwrapped'] = fix_dl(root)
    return serialize(root), s.stats, root, math


def convert_with_skill(raw, src, url, h1=''):
    """调用 skill 的 html_to_md.py。先 preprocess（Sanitizer，再拆列表、定义列表，保住公式），转换完再 fix_source_md。

    那是 skill 自己的脚本，不在这里改，只在副本里预处理。副本放在一个新的临时目录里，用完即删。
    -> (退出码, 输出, 错误输出, 公式列表：[{tex, svg, mode}]，见 fix_math)"""
    with open(raw, encoding='utf-8') as f:
        text = f.read()
    html_out, stats, _, math = preprocess(text, h1)
    tmp_dir = tempfile.mkdtemp(prefix='vt-convert-')
    try:
        tmp = os.path.join(tmp_dir, 'article.html')
        with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(html_out)
        code, out, err = run(HTML2MD, [tmp, src, '--url', url])
        if code == 0:
            stats['stray markers escaped'] = fix_source_md(src)
        return code, out + ''.join('\n%s: %d' % kv for kv in sorted(stats.items())), err, math
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# ---------------------------------------------------------------- 核对：原文 vs 生成的页面

class _Collect(HTMLParser):
    """共用的收集器：文本、图片地址、链接地址。文本片段直接相连，块级元素的边界补空格。"""

    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.stack = []          # [tag, classes, attrs]
        self.out = []
        self.images = []
        self.links = []

    def push(self, tag, classes, d):
        if tag not in VOID:
            self.stack.append([tag, classes, d])
            self.edge(tag)

    def pop(self, tag):
        classes = set()
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                classes = self.stack[i][1]
                del self.stack[i:]
                break
        self.edge(tag)
        return classes

    def edge(self, tag):
        if tag in BLOCK_TAGS:
            self.out.append(' ')

    def under(self, *names):
        """从内往外找第一个带这些 class 的祖先，返回它的 class 集合；没有则返回空集。"""
        for _, classes, _ in reversed(self.stack):
            if classes & set(names):
                return classes
        return set()

    def abs(self, url):
        """相对地址补全，并把 %28 这类转义还原、去掉空白：同一个地址在两侧可能写法不同。
        预处理时把写成 #https://… 的坏外链改正了，这里同样对待（要在补全之前，否则会被当成页内锚点）。"""
        if url.startswith('#http'):
            url = url[1:]
        url = urljoin(self.base, url) if url else url
        return re.sub(r'\s+', '', unquote(url)) if url else url

    def note_img(self, d):
        src = self.abs(d.get('src') or '')
        if src:
            self.images.append(src)

    def note_link(self, d):
        href = self.abs(d.get('href') or '')
        if href:
            self.links.append(href)


class RawArticle(_Collect):
    """抓到的 article：正文文本、图注序列、图片和链接。页内目录、提示块的图标栏、代码块标题、按钮不算正文。"""

    def __init__(self, base):
        super().__init__(base)
        self.in_article = 0
        self.fig = []            # 每个插图一个 {alt, title}；build.py 用 alt（像文件名的不算）作图注，没有时用标题
        self.captions = []
        self.in_fig_title = 0
        self.p_start = []        # 每个打开的 <p>：正文文本从 out 的哪里开始
        self.pending = []        # 段落里的 <span class="image">：段落除了它没有别的文字时，转换后是一幅带图注的插图
        self.ol_n = []           # 表格单元格里每个 <ol> 已数到的列表项编号
        self.formulas = []       # 公式（MathJax 的 <svg role="img">）的 LaTeX 源码，取自 aria-label

    def _cell(self):
        """当前是否在真正的表格单元格里：离这里最近的那层 table 是提示块的排版表（role=presentation）就不算。"""
        for i in range(len(self.stack) - 1, -1, -1):
            tag, _, d = self.stack[i]
            if tag == 'table':
                return d.get('role') != 'presentation'
        return False

    def _skip(self):
        for i, (tag, classes, _) in enumerate(self.stack):
            if (tag in ('script', 'style', 'aside', 'button') or classes & {'icon', 'anchor', 'toc', 'source-toolbox'}):
                return True
        return False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        classes = set((d.get('class') or '').split())
        if tag == 'article':
            self.in_article += 1
        if tag == 'figure' or 'imageblock' in classes or (tag == 'span' and 'image' in classes):
            self.fig.append({'alt': None, 'title': ''})
        if self.fig and tag == 'div' and 'title' in classes and self.stack and 'imageblock' in self.stack[-1][1]:
            self.in_fig_title += 1     # 紧挨着插图的 div.title 是图题
        if tag == 'ol':
            self.ol_n.append(0)
        parent = self.stack[-1][0] if self.stack else ''
        self.push(tag, classes, d)
        if tag == 'p':
            self.p_start.append(len(self.out))
        if not self.in_article or self._skip():
            return
        if tag == 'li' and self._cell():
            # 表格单元格里的列表：Markdown 表格放不了列表，转换后各项用标记连在一行里
            if parent == 'ol' and self.ol_n:
                self.ol_n[-1] += 1
                self.out.append('%d. ' % self.ol_n[-1])
            else:
                self.out.append('- ')
        if tag == 'svg' and d.get('role') == 'img':
            self.formulas.append(html.unescape(d.get('aria-label') or ''))
        if tag == 'img':
            self.note_img(d)
            if self.fig and self.fig[-1]['alt'] is None:
                alt = (d.get('alt') or '').strip()
                stem = os.path.splitext(os.path.basename(d.get('src') or ''))[0]
                # 像文件路径的、或者就是图片文件名的 alt，build.py 不当作图注
                self.fig[-1]['alt'] = '' if PATH_ALT.fullmatch(alt) or alt.lower() == stem.lower() else alt
        elif tag == 'a':
            self.note_link(d)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def _figure_closed(self, f, inline):
        caption = (f['alt'] or f['title']).strip()
        # 列表项、表格单元格里插不进整幅插图，转换后是行内图片，没有图注
        if caption and not inline:
            self.captions.append(re.sub(r'\s+', ' ', caption))

    def handle_endtag(self, tag):
        classes = self.pop(tag)
        if self.in_fig_title and tag == 'div' and 'title' in classes:
            self.in_fig_title -= 1
        inline = any(t in ('li', 'td', 'th') for t, _, _ in self.stack)
        if self.fig and (tag == 'figure' or (tag == 'div' and 'imageblock' in classes)):
            self._figure_closed(self.fig.pop(), inline)
        if self.fig and tag == 'span' and 'image' in classes:
            f = self.fig.pop()
            in_p = [i for i, (t, _, _) in enumerate(self.stack) if t == 'p']
            if in_p and not inline:
                self.pending.append((len(in_p), f))
            else:
                self._figure_closed(f, inline)
        if tag == 'ol' and self.ol_n:
            self.ol_n.pop()
        if tag == 'p' and self.p_start:
            text = ''.join(self.out[self.p_start.pop():]).strip()
            depth = len([1 for t, _, _ in self.stack if t == 'p']) + 1     # 刚关掉的这个 <p> 当初的嵌套深度
            keep = []
            for d, f in self.pending:
                if d < depth:
                    keep.append((d, f))
                elif not text:
                    self._figure_closed(f, False)      # 段落里只有这一幅图：转换后是插图，alt 作图注
            self.pending = keep
        if tag == 'article' and self.in_article:
            self.in_article -= 1

    def handle_data(self, data):
        if not self.in_article or self._skip():
            return
        self.out.append(data)
        if self.in_fig_title and self.fig:
            self.fig[-1]['title'] += data


class BuiltSource(_Collect):
    """生成页面里原文一侧：文本（.src 和代码块）、图注、图片和链接；不含目录、署名、译者说明、术语表。"""

    def __init__(self, base):
        super().__init__(base)
        self.in_article = 0
        self.captions = []
        self.cap = None
        self.formulas = []       # 换回了图形的公式（restore_math）；译文栏里跟着原文重复出现的不重复计数

    def _collect(self):
        if not self.in_article or self.cap is not None:     # 图注单独比对，不计入正文
            return False
        for tag, classes, _ in self.stack:
            if tag in ('script', 'style', 'button', 'section') or classes & {'tgt', 'byline', 'preface', 'glossary', 'code-bar', 'tn', 'toc'}:
                return False
        return bool(self.under('src', 'code'))

    def note_img(self, d):
        src = d.get('src') or ''
        orig = media_original(src)      # 已经下载到本地的图片在成品里是相对路径：换回原地址再比
        self.images.append(orig or self.abs(src))

    def note_link(self, d):
        href = d.get('href') or ''
        orig = attachment_original(href)     # 取回到本地的附件链接同理
        self.links.append(orig or self.abs(href))

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        classes = set((d.get('class') or '').split())
        if classes & {'src', 'code'}:
            self.out.append(' ')
        if tag == 'article' and d.get('id') == 'article':
            self.in_article += 1
        if tag == 'figcaption' and self.in_article:
            self.cap = []
        self.push(tag, classes, d)
        if not self.in_article:
            return
        if tag == 'svg' and d.get('role') == 'img' and not self.under('tgt'):
            self.formulas.append(html.unescape(d.get('aria-label') or ''))
        if tag == 'img' and not self.under('tgt'):
            self.note_img(d)                 # 译文栏里跟着原文重复出现的图片不重复计数
        elif tag == 'a' and self._collect():
            self.note_link(d)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        classes = self.pop(tag)
        if classes & {'src', 'code'}:
            self.out.append(' ')
        if tag == 'figcaption' and self.cap is not None:
            self.captions.append(re.sub(r'\s+', ' ', ''.join(self.cap)).strip())
            self.cap = None
        if tag == 'article' and self.in_article:
            self.in_article -= 1

    def handle_data(self, data):
        if self.cap is not None and self.under('src'):
            self.cap.append(data)
        if self._collect():
            self.out.append(data)


def parse_with(parser_cls, path, base):
    p = parser_cls(base)
    with open(path, encoding='utf-8') as f:
        p.feed(f.read())
    p.close()
    return p


def diff(counter_a, counter_b):
    """-> (只在 a 里的, 只在 b 里的)"""
    return counter_a - counter_b, counter_b - counter_a


# 核对顺序时不算正文的东西：页内目录、代码块旁的工具条和语言标题、提示块的图标、锚点链接、按钮
ORDER_SKIP_TAGS = {'script', 'style', 'aside', 'button', 'svg'}
ORDER_SKIP_CLASSES = {'toc', 'anchor', 'icon', 'source-toolbox'}


def raw_order(root):
    """抓到的 article：代码块（pre）的文本序列，和其余文本的词序列，都按文档顺序。
    每个代码块在词序列里占一个记号，这样代码块和前后的文字谁先谁后也比得到。
    有序列表的编号在原文里是列表标记、不是文字，而 source.md 的列表项带着编号，所以这里补上“1.”这样的记号。"""
    code, words, ol_count = [], [], {}

    def visit(n):
        for k in n.kids:
            if isinstance(k, str):
                words.extend(k.split())
            elif k.tag in ORDER_SKIP_TAGS or k.classes() & ORDER_SKIP_CLASSES:
                continue
            elif k.tag == 'div' and 'title' in n.classes() and n.tag == 'div' and 'listingblock' in n.classes():
                continue
            elif k.tag == 'pre':
                code.append(k.text())
                words.append(code_token(k.text(), True))
            elif k.tag == 'img':
                words.extend((k.attrs.get('alt') or '').split())
            elif k.tag == 'li' and n.tag == 'ol':
                ol_count[n] = ol_count.get(n, int(n.attrs.get('start') or 1) - 1) + 1
                words.append('%d.' % ol_count[n])
                visit(k)
            else:
                visit(k)
    visit(root)
    return code, words


def md_order(text):
    """source.md：代码块的文本序列，和其余文本的词序列（代码块同样占一个记号）。"""
    code, words, buf = [], [], None
    for line in text.split('\n'):
        if line.startswith('```'):
            if buf is None:
                buf = []
            else:
                code.append('\n'.join(buf))
                words.append(code_token(code[-1], False))
                buf = None
            continue
        if buf is not None:
            buf.append(line)
            continue
        line = re.sub(r'\]\([^)]*\)', ']', line)                   # 链接和图片的地址
        line = re.sub(r'\s*\{#[\w:-]+\}$', '', line)                # 标题的锚点
        line = re.sub(r'^<a id="[\w:-]+"></a>$', '', line)
        line = MATH_IN_MD.sub(' ', line)                            # 公式占位符：原文里是图形，没有文字
        words.extend(line.split())
    return code, words


def code_norm(text, decode):
    """比对用的代码文本。decode=True 表示 text 来自抓到的 HTML，实体（&amp;、&lt;…）要还原；
    source.md 里的代码已经是纯文本，不能再还原，否则 &copyInfo 会被当成 &copy; 实体。"""
    return re.sub(r'\s+', ' ', html.unescape(text) if decode else text).strip()


def code_token(text, decode):
    """代码块在词序列里的记号：以空白字符开头，order_core 不会动它。"""
    return '\x00' + hashlib.sha1(code_norm(text, decode).encode('utf-8')).hexdigest()[:12]


def order_core(tok, decode):
    """比对顺序用的词：必要时还原实体，去掉 markdown 的转义和所有标点，不分大小写。代码块的记号原样保留。"""
    if tok.startswith('\x00'):
        return tok
    return re.sub(r'\W+', '', (html.unescape(tok) if decode else tok).replace('\\', '')).lower()


def order_check(root, src_text):
    """顺序核对，补上逐词比对看不出的问题：内容都在，但位置错了。

    1. 代码块的先后必须和原文一致；
    2. source.md 里每连续 5 个词（代码块算一个词）在原文里都有位置，这些位置应当一直往前
       （倒退说明一段文字或一个代码块被挪了）。
    对不上的窗口（原文有、markdown 写法不同的）跳过，所以 matched 太少时这项检查没有意义。
    """
    raw_code, raw_words = raw_order(root)
    md_code, md_words = md_order(src_text)
    raw_code = [code_norm(t, True) for t in raw_code]
    md_code = [code_norm(t, False) for t in md_code]
    first_bad = next((i for i, (a, b) in enumerate(zip(raw_code, md_code)) if a != b), None)
    raw_words = [w for w in (order_core(t, True) for t in raw_words) if w]
    md_words = [w for w in (order_core(t, False) for t in md_words) if w]
    width = 5
    index = {}
    for i in range(len(raw_words) - width + 1):
        index.setdefault(tuple(raw_words[i:i + width]), []).append(i)
    last, matched, regress, samples = 0, 0, 0, []
    shingle = lambda i: tuple(md_words[i:i + width])  # noqa: E731
    for i in range(len(md_words) - width + 1):
        pos = index.get(shingle(i))
        if not pos:
            continue
        if len(pos) > 1:
            # 同样的 5 个词在原文里出现多次：只往前找，再看后面几个窗口支持哪一个位置，免得跳到重复的句子上
            cand = [p for p in pos if p >= last] or pos
            best, support = None, -1
            for p in cand:
                s = sum(1 for k in range(1, 5) if p + k in index.get(shingle(i + k), []))
                if s > support:
                    best, support = p, s
            nxt = best
        else:
            nxt = pos[0]
        if nxt < last:
            regress += 1
            if len(samples) < 3:
                samples.append(' '.join(md_words[i:i + width]))
        last = nxt
        matched += 1
    return {'code': sum(1 for a, b in zip(raw_code, md_code) if a != b) + abs(len(raw_code) - len(md_code)),
            'code_n': len(raw_code), 'first_bad': first_bad, 'code_sample': (raw_code[first_bad][:90] if first_bad is not None else ''),
            'matched': matched, 'windows': max(0, len(md_words) - width + 1), 'regress': regress, 'samples': samples}


def verify_source(pid):
    """抓到的原文和生成页面里的原文比对：逐词的文本、图注序列、图片地址、链接地址；
    再拿 source.md 和抓到的原文比顺序（代码块的先后、正文词语的位置）。"""
    base = page_url(pid)
    raw = parse_with(RawArticle, os.path.join(raw_dir(pid), 'article.html'), base)
    built = parse_with(BuiltSource, os.path.join(page_dir(pid), 'index.html'), base)
    tree = raw_tree(pid)
    with open(os.path.join(work_dir(pid), 'source.md'), encoding='utf-8') as f:
        order = order_check(tree, f.read())
    if not article_h1(tree):
        raw.out.append(' ' + (find_page(pid).get('label') or ''))      # 原文没有 h1 的页面：成品里补的是导航里的名字

    # 反引号有时紧贴着词（上游把代码标记写错了位置），比对时去掉
    words = lambda p: Counter(t.strip('`') for t in ''.join(p.out).split() if t.strip('`') and not CALLOUT_RE.match(t))  # noqa: E731
    a, b = words(raw), words(built)
    text_raw, text_built = a - b, b - a
    img_raw, img_built = diff(Counter(raw.images), Counter(built.images))
    link_raw, link_built = diff(Counter(raw.links), Counter(built.links))
    cap_raw, cap_built = diff(Counter(raw.captions), Counter(built.captions))
    formula_raw, formula_built = diff(Counter(raw.formulas), Counter(built.formulas))     # 公式图形：个数和源码都要对上
    size = lambda *cs: sum(sum(c.values()) for c in cs)  # noqa: E731
    return {
        'ok': not size(text_raw, text_built, img_raw, img_built, link_raw, link_built, cap_raw, cap_built, formula_raw, formula_built)
             and not order['code'] and not order['regress'],
        'n_words': sum(a.values()), 'n_images': len(raw.images), 'n_links': len(raw.links), 'n_formulas': len(raw.formulas),
        'text': [text_raw.most_common(40), text_built.most_common(40)],
        'images': [img_raw.most_common(20), img_built.most_common(20)],
        'links': [link_raw.most_common(30), link_built.most_common(30)],
        'captions': [cap_raw.most_common(20), cap_built.most_common(20)],
        'formulas': [formula_raw.most_common(20), formula_built.most_common(20)],
        'order': order,
    }


def stray_labels(text):
    """代码块后面孤零零的一个词（bash、cmake…）：界面上的语言标签漏进了正文。返回行号。"""
    lines = text.split('\n')
    out, in_code = [], False
    for k, line in enumerate(lines):
        if line.startswith('```'):
            if in_code and k + 2 < len(lines) and lines[k + 1].strip() and lines[k + 2].strip() == '' \
                    and re.fullmatch(r'[A-Za-z0-9+#]{1,12}', lines[k + 1].strip()):
                out.append(k + 2)
            in_code = not in_code
    return out


def annotate(v, src):
    """把 source.md 的静态检查并入核对结果。"""
    with open(src, encoding='utf-8') as f:
        v['stray'] = stray_labels(f.read())
    v['ok'] = v['ok'] and not v['stray']
    return v


def verify_line(v):
    o = v.get('order') or {}
    order = []
    if o.get('code'):
        order.append('code order %d of %d (first #%s)' % (o['code'], o['code_n'], o.get('first_bad')))
    if o.get('regress'):
        order.append('text order %d' % o['regress'])
    if v['ok']:
        return 'verify ok (%d words, %d images, %d links%s)' % (
            v['n_words'], v['n_images'], v['n_links'], ', %d formulas' % v['n_formulas'] if v.get('n_formulas') else '')
    parts = ['stray lines %s' % v['stray']] if v.get('stray') else []
    parts += order
    for key, label in (('text', 'text'), ('images', 'img'), ('links', 'link'), ('captions', 'caption'), ('formulas', 'formula')):
        a, b = v[key]
        if a or b:
            parts.append('%s raw-%d built+%d' % (label, sum(c for _, c in a), sum(c for _, c in b)))
    return 'verify DIFF ' + ' | '.join(parts)


def print_verify(v):
    short = lambda items: [('%s x%d' % (str(k)[:110], n)) for k, n in items[:8]]  # noqa: E731
    for key in ('text', 'images', 'links', 'captions', 'formulas'):
        a, b = v[key]
        if a or b:
            print('    %-8s only in raw:   %s' % (key, short(a)))
            print('    %-8s only in built: %s' % (key, short(b)))
    o = v.get('order') or {}
    if o.get('code') and o.get('first_bad') is not None:
        print('    order    first code block that differs (raw #%d): %s' % (o['first_bad'], o['code_sample']))
    for s in o.get('samples') or []:
        print('    order    text out of place: %s' % s)
    if o.get('matched', 1) < 10 and o.get('windows', 0) >= 10:
        print('    order    only %d of %d windows matched: the order check says nothing here' % (o['matched'], o['windows']))


# ---------------------------------------------------------------- 准备

def shared_glossary():
    """-> [[英文, 中文, 是否显示在页面术语表], …]"""
    return [list(t) + [1] * (3 - len(t)) for t in (load_json(os.path.join(SHARED, 'glossary.json'), {}) or {}).get('terms', [])]


def page_glossary(pid):
    """全站术语表里出现在本页正文（不含代码）里的条目，加上本页自己补充的条目。"""
    with open(os.path.join(work_dir(pid), 'source.md'), encoding='utf-8') as f:
        text = f.read()
    low = re.sub(r'(?ms)^```.*?^```[^\n]*', '', text).lower()
    rows = []
    for en, zh, show in shared_glossary():
        if not show:
            continue
        pat = r'(?<![a-z0-9])' + re.escape(en.lower()) + r's?(?![a-z0-9])'   # 允许简单的复数 -s
        if re.search(pat, low):
            rows.append([en, zh])
    extra = load_json(os.path.join(work_dir(pid), 'glossary_extra.json'), {}) or {}
    have = {r[0].lower() for r in rows}
    for en, zh in extra.get('terms', []):
        if en.lower() not in have:
            rows.append([en, zh])
    return rows


def write_meta(pid, page):
    g = group_info(page['group'])
    meta = {
        'source': 'en',
        'target': 'zh-CN',
        'author': g['author'],
        'author_url': g['author_url'],
        'source_url': page_url(pid),
        'license': page.get('license') or g['license'],
        'license_url': '' if page.get('license') else g['license_url'],
        'revision': 'latest',
        'glossary': page_glossary(pid),
    }
    meta = {k: v for k, v in meta.items() if v not in ('', [])}
    save_json(os.path.join(work_dir(pid), 'meta.json'), meta)


def prepare_page(pid, force=False, verbose=False, remap=False):
    """转换、核对、分块、冻结、预检。remap=True 用于转换结果变了的页面：重新分块后按原文把旧译文
    对到新的块号上，全部对上就直接 finish。-> 状态字符串"""
    page = find_page(pid)
    work = work_dir(pid)
    src = os.path.join(work, 'source.md')
    raw = os.path.join(raw_dir(pid), 'article.html')
    built = os.path.join(page_dir(pid), 'index.html')
    if not os.path.exists(raw):
        return 'not fetched'
    done = os.path.join(work, '.done')
    if os.path.exists(done) and not remap:
        return 'already finished'
    if remap:
        # 旧译文当初对着翻译的分块清单：完成过的页面有 blocks.done.txt，翻到一半的就是当前的 blocks.txt
        ref = 'blocks.done.txt' if os.path.exists(os.path.join(work, 'blocks.done.txt')) else 'blocks.txt'
        old = (read_blocks(pid, ref), read_zh(pid))
        archive_zh(pid)                  # 旧译文的块号已经对不上新分块，先挪走，否则预检会报错
        if os.path.exists(done):
            os.remove(done)
    else:
        old = (None, None)
    os.makedirs(work, exist_ok=True)
    report = {}
    math_path = os.path.join(work, 'math.json')
    if force or remap or not os.path.exists(src):
        code, out, err, math = convert_with_skill(raw, src, page_url(pid), h1=page.get('label') or '')
        if code != 0 or not os.path.exists(src):
            fail('html_to_md failed for %s\n%s\n%s' % (pid, out, err))
        report['convert'] = [l for l in out.splitlines() if l.strip()]
        if math:
            save_json(math_path, math)          # restore_math 要用它把占位符换回公式图形
        elif os.path.exists(math_path):
            os.remove(math_path)
    meta_path = os.path.join(work, 'meta.json')
    if not os.path.exists(meta_path):      # dump 要先知道目标语言，所以 meta.json 必须在它之前
        write_meta(pid, page)
    steps = [('dump', ['dump', work]), ('freeze', ['freeze', work]), ('precheck', ['build', work, built, '--partial'])]
    for name, sargs in steps:
        code, out, err = run(BUILD, sargs)
        if name == 'precheck':
            report['precheck'] = [l for l in out.splitlines() if 'stray' in l or 'unresolved' in l or 'ERROR' in l or 'warning' in l.lower()]
            if code == 0:
                report['formulas restored'], report['formula placeholders left'] = restore_math(pid, built)   # 核对的是成品
                report['images local'], report['images remote'] = localize_media(pid, built)
                report['attachments local'], report['attachments remote'] = localize_attachments(pid, built)
        if code != 0:
            print('[prepare] %s: %s FAILED\n%s\n%s' % (pid, name, out, err))
            return 'failed at ' + name
    blocks = blocks_of(pid)
    kinds = Counter(t.rstrip('>*') for _, t in blocks)
    trans_chars = 0
    with open(os.path.join(work, 'blocks.txt'), encoding='utf-8') as f:
        for line in f:
            m = BLOCK_RE.match(line)
            if m and '|' in line and not m.group(2).startswith('code'):
                trans_chars += len(line.split('|', 1)[1].rstrip('\r\n'))
    v = annotate(verify_source(pid), src)
    report.update({'prepared': now(), 'blocks': len(blocks), 'kinds': dict(kinds), 'translate_chars': trans_chars, 'verify': v})
    save_json(os.path.join(work, '.prepare.json'), report)
    rawmeta = load_json(os.path.join(raw_dir(pid), 'meta.json'), {}) or {}
    if rawmeta.get('h1'):
        pages = load_pages()
        for p in pages['pages']:
            if p['id'] == pid and not p.get('title_en'):
                p['title_en'] = re.sub(r'\s+', ' ', rawmeta['h1']).strip()
                save_json(os.path.join(ROOT, 'pages.json'), pages)
    print('[prepare] %s | %d blocks %s | translate %d chars | %s' % (pid, len(blocks), dict(kinds), trans_chars, verify_line(v)))
    if not v['ok'] and verbose:
        print_verify(v)
    if not remap:
        return 'ok' if v['ok'] else 'ok, verify diff'
    items, missing = remap_translations(pid, *old)
    print('[remap] %s | reused %d translations | %d blocks need a new translation' % (pid, len(items), len(missing)))
    for bid, txt in missing:
        print('    %s  %s' % (bid, txt[:200]))
    if missing:
        return 'remap: %d blocks to translate' % len(missing)
    ok, lines = finish_page(pid, max_warn=8)
    print('\n'.join(lines))
    return 'ok, remapped' if ok else 'remap finish FAILED'


def raw_tree(pid):
    with open(os.path.join(raw_dir(pid), 'article.html'), encoding='utf-8') as f:
        return parse_tree(f.read())


def read_source(pid):
    path = os.path.join(work_dir(pid), 'source.md')
    with open(path, encoding='utf-8') as f:
        return f.read()


def sanitize(raw_text):
    """Sanitizer 输出的 HTML 和它的树。"""
    s = Sanitizer()
    s.feed(raw_text)
    s.close()
    text = ''.join(s.out)
    return text, parse_tree(text)


def cmd_scan_lists(args):
    """全站扫一遍：哪些页面的列表项里有代码块等会被 html_to_md.py 挪位置的内容，预处理会拆哪些列表。
    顺带核对语法树原样重新输出后和输入逐字相同。"""
    want = args.group.split(',') if args.group else None
    total = Counter()
    for p in load_pages()['pages']:
        if want and p['group'] not in want:
            continue
        path = os.path.join(raw_dir(p['id']), 'article.html')
        if not os.path.exists(path):
            continue
        with open(path, encoding='utf-8') as f:
            text, root = sanitize(f.read())
        total['pages'] += 1
        if serialize(parse_tree(text)) != text:
            total['roundtrip differs'] += 1
            print('ROUNDTRIP DIFFERS: %s' % p['id'])
        n_split = fix_lists(root)
        if n_split:
            total['pages with lists to split'] += 1
            total['lists to split'] += n_split
            print('%-84s %2d lists  [%s]' % (p['id'][:84], n_split, state_of(p['id'])))
    print(dict(total))


def cmd_rehearse(args):
    """试转换一页，不动页面目录：现在的 source.md 和重新转换的结果各做一次顺序核对，并列出两者的差别。"""
    pid = norm_id(args.id)
    work = work_dir(pid)
    with open(os.path.join(raw_dir(pid), 'article.html'), encoding='utf-8') as f:
        text = f.read()
    clean, _ = sanitize(text)
    print('roundtrip identical: %s' % (serialize(parse_tree(clean)) == clean))
    html_out, stats, _, math = preprocess(text, (find_page(pid).get('label') or ''))
    print('preprocessing: %s' % dict(stats))
    tmp_dir = tempfile.mkdtemp(prefix='vt-rehearse-')
    try:
        tmp_html, tmp_md = os.path.join(tmp_dir, 'article.html'), os.path.join(tmp_dir, 'source.md')
        with open(tmp_html, 'w', encoding='utf-8', newline='\n') as f:
            f.write(html_out)
        code, out, err = run(HTML2MD, [tmp_html, tmp_md, '--url', page_url(pid)])
        if code != 0:
            fail('html_to_md failed\n%s\n%s' % (out, err))
        n = fix_source_md(tmp_md)
        with open(tmp_md, encoding='utf-8') as f:
            new_md = f.read()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    print('stray markers escaped: %d lines' % n)
    tree = parse_tree(text)
    empty = {'text': [[], []], 'images': [[], []], 'links': [[], []], 'captions': [[], []], 'formulas': [[], []], 'stray': [],
             'n_words': 0, 'n_images': 0, 'n_links': 0, 'n_formulas': 0}

    def line(src_text):
        o = order_check(tree, src_text)
        return '%s (%s)' % (verify_line(dict(empty, ok=not o['code'] and not o['regress'], order=o)),
                            'order ok' if not o['code'] and not o['regress'] else 'ORDER PROBLEM'), o
    old = os.path.join(work, 'source.md')
    if os.path.exists(old):
        print('current source.md : %s' % line(read_source(pid))[0])
    text_line, v = line(new_md)
    print('fresh conversion  : %s' % text_line)
    print_verify(dict(empty, order=v))
    if os.path.exists(old):
        import difflib
        diff = list(difflib.unified_diff(read_source(pid).split('\n'), new_md.split('\n'), 'current', 'fresh', lineterm='', n=0))
        for line in diff[:int(args.max_lines)]:
            print(line[:220])
        if len(diff) > int(args.max_lines):
            print('... %d more diff lines' % (len(diff) - int(args.max_lines)))


def cmd_prepare(args):
    prepare_page(norm_id(args.id), force=args.force, verbose=True, remap=args.remap)


def cmd_prepare_all(args):
    want = args.group.split(',') if args.group else None
    pages = [p for p in load_pages()['pages'] if want is None or p['group'] in want]
    counts = Counter()
    for p in pages:
        if not os.path.exists(os.path.join(raw_dir(p['id']), 'article.html')):
            counts['not fetched'] += 1
            continue
        counts[prepare_page(p['id'], force=args.force, verbose=args.verbose)] += 1
    print('prepare-all: %s' % dict(counts))


def cmd_verify_all(args):
    """全站核对（正在翻译、还没有 .done 的页面跳过）：只列出有问题的页面。-> 退出码 0 表示全部通过。"""
    want = args.group.split(',') if args.group else None
    counts, bad = Counter(), 0
    for p in load_pages()['pages']:
        pid = p['id']
        if want and p['group'] not in want:
            continue
        st = state_of(pid)
        if st in ('none', 'raw', 'part'):
            counts['skipped (' + st + ')'] += 1
            continue
        counts['checked'] += 1
        try:
            v = annotate(verify_source(pid), os.path.join(work_dir(pid), 'source.md'))
        except (OSError, AssertionError) as e:
            counts['error'] += 1
            print('ERROR %s: %s' % (pid, e))
            continue
        if v['ok']:
            counts['ok'] += 1
        else:
            bad += 1
            print('%s | %s' % (pid, verify_line(v)))
            print_verify(v)
    print('verify-all: %s' % dict(counts))
    sys.exit(1 if bad or counts['error'] else 0)


def cmd_verify(args):
    pid = norm_id(args.id)
    v = annotate(verify_source(pid), os.path.join(work_dir(pid), 'source.md'))
    print('%s | %s' % (pid, verify_line(v)))
    print_verify(v)


# ---------------------------------------------------------------- 收尾

def title_zh_of(pid):
    path = os.path.join(page_dir(pid), 'index.html')
    if not os.path.exists(path):
        return ''
    with open(path, encoding='utf-8') as f:
        m = re.search(r'<h1[^>]*id="title".*?<span class="tgt"[^>]*>(.*?)</span>', f.read(), re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ''


ZH_ENTRY = re.compile(r'@@ (b\d+)\s*$')


def read_blocks(pid, name='blocks.txt'):
    """work/<name>（默认 blocks.txt）-> [(块号, 类型, 原文)]。
    一行一块：「b012 p  L34  | 原文」；代码块是「b058 code cpp  L114  (15 lines, kept as is)」，分隔线没有原文，二者原文记为空串。"""
    out = []
    with open(os.path.join(work_dir(pid), name), encoding='utf-8') as f:
        for line in f.read().split('\n'):
            m = re.match(r'(b\d+)\s+(\S+)\s+(.*)$', line)
            if m:
                rest = m.group(3)
                text = rest[rest.index('|') + 2:] if rest.count('|') else ''     # 竖线和它后面的一个空格
                if text.strip() == NO_TEXT:                                     # 没有文字的图注
                    text = ''
                out.append((m.group(1), m.group(2), text.rstrip('\r')))
            elif BLOCK_RE.match(line):
                fail('unknown block line in %s: %s' % (pid, line[:120]))
    return out


def read_zh(pid):
    """work/zh/*.txt -> {块号: 译文}。第一个 @@ 之前的行是说明，不算。"""
    out, cur = {}, None
    for path in sorted(glob.glob(os.path.join(work_dir(pid), 'zh', '*.txt'))):
        with open(path, encoding='utf-8') as f:
            started = False
            for line in f.read().split('\n'):
                m = ZH_ENTRY.match(line)
                if m:
                    cur = m.group(1)
                    out[cur] = []
                    started = True
                elif started and cur is not None:
                    out[cur].append(line.rstrip('\r'))
    return {k: '\n'.join(v).strip() for k, v in out.items()}


def write_zh(pid, items):
    """[(块号, 译文)] -> work/zh/01.txt、02.txt…，每 50 块一个文件，旧的 .txt 先删掉。"""
    zh = os.path.join(work_dir(pid), 'zh')
    for name in os.listdir(zh):
        if name.endswith('.txt'):
            os.remove(os.path.join(zh, name))
    n_files = max(1, -(-len(items) // 50))
    for i in range(n_files):
        chunk = items[i * 50:(i + 1) * 50]
        text = ['# %s 译文 %d/%d（%s–%s）' % (pid, i + 1, n_files, chunk[0][0], chunk[-1][0]), ''] if chunk else []
        for bid, t in chunk:
            text += ['@@ ' + bid, t, '']
        with open(os.path.join(zh, '%02d.txt' % (i + 1)), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(text))


def archive_zh(pid):
    """把 work/zh/*.txt 挪到 work/zh_prev/ 备查（.source 留在原处）。"""
    work = work_dir(pid)
    zh, prev = os.path.join(work, 'zh'), os.path.join(work, 'zh_prev')
    os.makedirs(prev, exist_ok=True)
    for name in os.listdir(zh):
        if name.endswith('.txt'):
            os.replace(os.path.join(zh, name), os.path.join(prev, name))


def remap_translations(pid, old_blocks, old_zh):
    """重新分块之后，按原文把旧译文对到新的块号上。
    old_blocks 必须是旧译文当初对着翻译的那份分块清单（blocks.done.txt）。
    原文没变的块自动对上；被拆开或并过的块对不上，要人工重译。
    -> (对上的 [(块号, 译文)], 没对上的 [(块号, 原文)])"""
    pool = {}
    for bid, _, txt in old_blocks:
        if txt and old_zh.get(bid):
            pool.setdefault(txt, []).append(old_zh[bid])
    items, missing, used = [], [], Counter()
    for bid, _, txt in read_blocks(pid):
        if not txt:
            continue
        k = used[txt]
        if k < len(pool.get(txt, [])):
            items.append((bid, pool[txt][k]))
            used[txt] += 1
        else:
            missing.append((bid, txt))
    write_zh(pid, items)
    return items, missing


def braces_only_in_code(path):
    """生成页面里的 “{{” 是不是全都出现在代码块（pre / code）里。"""
    with open(path, encoding='utf-8') as f:
        root = parse_tree(f.read())
    for n in itertools.chain([root], all_nodes(root)):
        for k in n.kids:
            if isinstance(k, str) and '{{' in k:
                cur = n
                while cur is not None and cur.tag not in ('pre', 'code'):
                    cur = cur.parent
                if cur is None:
                    return False
    return True


def finish_page(pid, max_warn=60):
    """刷新术语表、build、check，通过后写 work/.done。-> (是否通过, 要打印的行)"""
    work = work_dir(pid)
    built = os.path.join(page_dir(pid), 'index.html')
    if not os.path.exists(os.path.join(work, 'meta.json')):
        fail('meta.json missing; run: vt.py prepare %s' % pid)
    meta = load_json(os.path.join(work, 'meta.json'))
    meta['glossary'] = page_glossary(pid)
    save_json(os.path.join(work, 'meta.json'), meta)
    auto_fill_formulas(pid)                # 只含公式占位符的块：译文原样照抄，写进 zh/00_formula.txt
    code, out, err = run(BUILD, ['build', work, built])
    lines = out.splitlines() + err.splitlines()
    errors = [l for l in lines if 'ERROR' in l]
    warns = [l for l in lines if l.startswith('WARN')]
    code2, out2, err2 = run(BUILD, ['check', work, built])
    last = out2.strip().splitlines()[-1:] or ['']
    fails = [l[5:] for l in out2.splitlines() if l.startswith('FAIL ')]
    ok = code == 0 and code2 == 0 and last[0] == 'OK' and not errors
    note = ''
    if not ok and code2 == 1 and fails == ['leftover template placeholder'] and braces_only_in_code(built):
        # build.py 的 check 在整页 HTML 里找 “{{”，代码块里 C++ 的聚合初始化 {{…}} 也会被当成残留的模板占位符
        ok, note = True, '（leftover template placeholder 是误报：{{ 只出现在代码块里）'
    # check 比对的是页面里的公式占位符文本，所以检查完了才把占位符换回公式图形（见 fix_math）
    n_math, n_left = restore_math(pid, built)
    if n_left:
        ok = False
        shown.append('  公式占位符有 %d 处没能换回公式图形：译文里的 ⟦…⟧ 和原文不一致？' % n_left)
    math_note = ' | 公式 %d' % n_math if n_math else ''
    n_local, n_remote = localize_media(pid, built)         # 已下载的图片改成相对路径；没下载的仍链接原网站
    media_note = ' | 图片 本地 %d%s' % (n_local, '，外链 %d' % n_remote if n_remote else '') if n_local + n_remote else ''
    n_att, n_att_remote = localize_attachments(pid, built)     # 示例代码等附件的下载链接同理
    media_note += ' | 附件 本地 %d%s' % (n_att, '，外链 %d' % n_att_remote if n_att_remote else '') if n_att + n_att_remote else ''
    inject_sidenav(pid, built)                      # 全站目录侧边栏：页面自己的小节目录挪进去，挂上共享的样式和脚本
    summary = [l for l in out.splitlines() if re.match(r'^\d+ blocks', l)] + out2.strip().splitlines()[-1:]
    shown = ['[finish] %s | %s%s%s%s | WARN %d' % (pid, 'OK' if ok else 'FAILED', note, math_note, media_note, len(warns))]
    shown += errors
    if not ok:
        shown += (out2 + err2).splitlines()[:30]
    limit = int(max_warn)
    shown += ['  ' + l for l in warns[:limit]]
    if len(warns) > limit:
        shown.append('  ... %d more WARN lines' % (len(warns) - limit))
    if ok and note:
        summary[-1:] = ['OK' + note]          # check 的最后一行是 “1 PROBLEM(S)”，换成说明，免得看起来像没通过
    shown += ['  ' + l for l in summary[:3]]
    if ok:
        # 译文是对着这份分块清单写的；以后转换结果变了，重映射靠它把旧译文对到新的块号上
        shutil.copyfile(os.path.join(work, 'blocks.txt'), os.path.join(work, 'blocks.done.txt'))
        save_json(os.path.join(work, '.done'), {
            'finished': now(), 'blocks': len(blocks_of(pid)), 'warn_lines': len(warns), 'title_zh': title_zh_of(pid),
            'check': 'OK' + note})
    return ok, shown


def strip_code_spans(text):
    return re.sub(r'`[^`]*`', '', text)


def term_pattern(en):
    # 前面不能紧挨着连字符：G-Buffer 里的 Buffer 不是单独的 buffer，metallic-roughness 里的 roughness 另有整条的术语
    return re.compile(r'(?<![A-Za-z0-9-])' + re.escape(en) + r's?(?![A-Za-z0-9])', re.I)


def expected_zh(en, zh):
    """译文里应当出现的写法：术语表写“保留英文”的是英文原词，否则是括号前面的中文部分。"""
    return en if zh.startswith('保留英文') else re.split(r'[（(]', zh)[0]


def is_acronym(en):
    """PBR、BRDF、HDR、CI/CD 这类缩写。"""
    return bool(re.fullmatch(r'[A-Z][A-Za-z0-9+/\-.]{0,9}', en)) and sum(ch.isupper() for ch in en) >= 2


def term_missing(en, zh, text):
    """译文 text 里没有术语 en 对应的写法。缩写沿用缩写也算对（首次出现之后不再写全称）；
    术语中间补了括号英文原词的也算对（金属度-粗糙度（metallic-roughness）工作流）。"""
    want = expected_zh(en, zh).lower()
    bare = re.sub(r'（[^（）]*）|\([^()]*\)', '', text).lower()
    ok = [want in text.lower(), want in bare, is_acronym(en) and en.lower() in text.lower(),
          want.endswith('性') and want[:-1] in text.lower()]          # 可伸缩性 / 可伸缩的
    return not any(ok)


def term_spans(en, prose):
    """术语 en（允许简单的复数 -s）在原文 prose 里的各个出现位置 [(起, 止)]。"""
    return [m.span() for m in term_pattern(en).finditer(prose)]


def cmd_qa_terms(args):
    """已完成页面的术语一致性：原文某块里（代码之外）出现了全站术语表里的词，译文里却没有对应的写法时列出来。
    结果供人工判断：有的是换了说法，有的是漏译或不一致。"""
    want = args.group.split(',') if args.group else None
    terms = [(en, zh) for en, zh, show in shared_glossary() if show]
    rows, pairs, pages = [], 0, 0
    for p in load_pages()['pages']:
        pid = p['id']
        if (want and p['group'] not in want) or state_of(pid) != 'done':
            continue
        pages += 1
        zh = read_zh(pid)
        for bid, typ, txt in read_blocks(pid):
            t = zh.get(bid)
            if not txt or not t or typ.startswith('code'):
                continue
            pairs += 1
            prose = strip_code_spans(re.sub(r'\]\([^)]*\)', ']', txt))      # 代码之外、链接地址之外
            # 短术语落在长术语里面的不算（build artifact 里的 artifact、shadow mapping 里的 mapping）：只看没被长术语盖住的出现位置
            spans = {en: term_spans(en, prose) for en, _ in terms if en.lower() in prose.lower()}
            for en, z in terms:
                mine = spans.get(en) or []
                if not mine:
                    continue
                covered = [(a, b) for other, other_spans in spans.items() if len(other) > len(en)
                           for a, b in other_spans if any(a <= s and e <= b for s, e in mine)]
                if all(any(a <= s and e <= b for a, b in covered) for s, e in mine):
                    continue
                if term_missing(en, z, t):
                    rows.append((en, z, pid, bid, prose, t))
    by_term = {}
    for en, z, pid, bid, prose, t in rows:
        by_term.setdefault((en, z), []).append((pid, bid, prose, t))
    print('qa-terms: %d pages, %d translated blocks, %d term misses on %d terms' % (pages, pairs, len(rows), len(by_term)))
    for (en, z), hits in sorted(by_term.items(), key=lambda kv: -len(kv[1]))[:int(args.max_terms)]:
        print('%s → %s  x%d' % (en, z, len(hits)))
        for pid, bid, prose, t in hits[:int(args.max_examples)]:
            print('    %s %s' % (pid, bid))
            print('        原文: %s' % prose[:int(args.width)])
            print('        译文: %s' % t[:int(args.width)])


def cmd_zh_sub(args):
    """对所有已完成页面的译文做统一的替换（统一术语、写法）：json 文件形如
    {"subs": [["正则", "替换"], ["正则", "替换", "原文正则"], …], "pages": ["页面id", …]}。
    pages 省略时是全部已完成的页面。带第三个元素的替换只用于原文匹配它的块（同一个中文词在原文里是不同的英文词时用）。
    "no_code": true 时不动代码块（产品名、命令行在代码里保留英文）。有改动的页面重新 finish。"""
    spec = load_json(args.file) or {}
    subs = [(re.compile(x[0]), x[1], re.compile(x[2], re.I) if len(x) > 2 else None) for x in spec.get('subs', [])]
    if not subs:
        fail('no subs in %s' % args.file)
    only = set(spec.get('pages') or [])
    changed_pages, n_blocks = 0, 0
    for p in load_pages()['pages']:
        pid = p['id']
        if state_of(pid) != 'done' or (only and pid not in only):
            continue
        zh = read_zh(pid)
        blocks = read_blocks(pid)
        src = {bid: txt for bid, _, txt in blocks}
        code = {bid for bid, typ, _ in blocks if typ.startswith('code')} if spec.get('no_code') else set()
        new = {bid: t if bid in code else apply_subs(t, [(pat, rep) for pat, rep, en in subs if en is None or en.search(src.get(bid, ''))])
               for bid, t in zh.items()}
        diff = [bid for bid in zh if new[bid] != zh[bid]]
        if not diff:
            continue
        changed_pages += 1
        n_blocks += len(diff)
        order = [bid for bid, _, _ in blocks]
        write_zh(pid, [(bid, new[bid]) for bid in order if bid in new])
        ok, lines = finish_page(pid, max_warn=0)
        print('[zh-sub] %s | %d blocks changed | %s' % (pid, len(diff), lines[0].split('|')[1].strip()[:70] if ok else 'FINISH FAILED'))
        if not ok:
            print('\n'.join(lines[:10]))
    print('zh-sub: %d blocks on %d pages' % (n_blocks, changed_pages))


def apply_subs(text, subs):
    for pat, rep in subs:
        text = pat.sub(rep, text)
    return text


def cmd_fill(args):
    """补上或替换个别块的译文：json 文件形如 {"b015": "译文", …}。和已有译文合并后按块号顺序重写
    work/zh/，然后 finish。键以下划线开头的（如 _comment）忽略。"""
    pid = norm_id(args.id)
    add = load_json(args.file)
    if not add:
        fail('cannot read %s' % args.file)
    order = [bid for bid, _, _ in read_blocks(pid)]
    unknown = [k for k in add if not k.startswith('_') and k not in order]
    if unknown:
        fail('unknown block ids: %s' % unknown)
    zh = read_zh(pid)
    zh.update({k: v for k, v in add.items() if not k.startswith('_')})
    write_zh(pid, [(bid, zh[bid]) for bid in order if bid in zh])
    print('[fill] %s | %d blocks have translations' % (pid, sum(1 for bid in order if bid in zh)))
    ok, lines = finish_page(pid, int(args.max_warn or 60))
    print('\n'.join(lines))
    sys.exit(0 if ok else 1)


def cmd_finish(args):
    ok, lines = finish_page(norm_id(args.id), int(args.max_warn or 60))
    print('\n'.join(lines))
    sys.exit(0 if ok else 1)


# ---------------------------------------------------------------- 进度

def cmd_status(args):
    data = load_pages()
    states = {p['id']: state_of(p['id']) for p in data['pages']}
    total = Counter(states.values())
    print('progress: %d / %d pages done' % (total.get('done', 0), len(states)))
    for g in GROUPS:
        ps = [p for p in data['pages'] if p['group'] == g['key']]
        c = Counter(states[p['id']] for p in ps)
        todo = [p['id'] for p in ps if states[p['id']] != 'done']
        chars = sum(prepare_chars(p['id']) for p in ps if states[p['id']] in ('ready', 'part'))
        print('  %-12s done %3d / %3d | raw %3d ready %3d part %2d | 待译 %6d 字符 | todo: %s' % (
            g['key'], c.get('done', 0), len(ps), c.get('raw', 0), c.get('ready', 0), c.get('part', 0), chars,
            ', '.join(todo[:8]) + (' ...' if len(todo) > 8 else '') if todo else '-'))
    if args.write:
        # 完成的页面：中文标题取自页面里 h1 的译文
        for p in data['pages']:
            d = load_json(os.path.join(work_dir(p['id']), '.done'))
            if d and d.get('title_zh'):
                p['title_zh'] = d['title_zh']
        data['updated'] = now()
        save_json(os.path.join(ROOT, 'pages.json'), data)
        write_sidenav_data(data)                   # 侧边栏的数据：分组、章节、各页标题
        save_text(os.path.join(ROOT, 'PROGRESS.md'), render_progress(data, states))
        save_text(os.path.join(ROOT, 'index.html'), render_index(data, states))
        print('wrote PROGRESS.md, index.html and _shared/%s' % SNAV_FILES[1])


def cmd_set_titles(args):
    """把 {页面id: 中文标题} 合并进 pages.json，作为目录规划和译者的标题依据。"""
    data = load_pages()
    table = load_json(args.file)
    if not table:
        fail('cannot read %s' % args.file)
    known = {p['id'] for p in data['pages']}
    n = 0
    for p in data['pages']:
        if p['id'] in table:
            p['title_zh'] = table[p['id']]
            n += 1
    unknown = [k for k in table if k not in known and not k.startswith('_')]
    save_json(os.path.join(ROOT, 'pages.json'), data)
    write_sidenav_data(data)                       # 侧边栏里显示的就是这些标题
    print('titles set: %d; unknown ids: %s' % (n, unknown or 'none'))


def cmd_todo(args):
    """列出接下来要翻译的页面（已准备、还没有译文的），附准确的块数。"""
    want = args.group.split(',') if args.group else None
    n = 0
    for p in load_pages()['pages']:
        if (want and p['group'] not in want) or state_of(p['id']) != 'ready':
            continue
        blocks = blocks_of(p['id'])
        trans = sum(1 for _, t in blocks if not t.startswith('code'))
        if os.path.exists(os.path.join(work_dir(p['id']), 'math.json')):      # 独占一行的公式由 finish 自动照抄
            trans -= sum(1 for _, _, txt in read_blocks(p['id']) if is_math_block(txt))
        print('%s | h1: %s | 中文标题: %s | %d 块（可译 %d） | 待译 %d 字符' % (
            p['id'], p.get('title_en') or p['label'], p.get('title_zh') or '-', len(blocks), trans, prepare_chars(p['id'])))
        n += 1
        if n >= int(args.count):
            break


def cmd_add_terms(args):
    """把 {"terms": [[英文, 中文], …]} 并入全站术语表；已有同名英文词条的不覆盖。
    词条带第三个元素 0（不在页面的术语表里显示）而英文 Already 存在时，只把已有词条改成不显示。"""
    path = os.path.join(SHARED, 'glossary.json')
    data = load_json(path) or {'terms': []}
    have = {t[0].lower(): t for t in data['terms']}
    added, hidden = [], []
    for t in (load_json(args.file) or {}).get('terms', []):
        t = list(t)
        if t[0].lower() in have:
            old = have[t[0].lower()]
            if len(t) > 2 and not t[2] and (len(old) < 3 or old[2]):
                old[2:] = [0]
                hidden.append(t[0])
            continue
        data['terms'].append(t)
        have[t[0].lower()] = t
        added.append(t[0])
    data['terms'].sort(key=lambda t: t[0].lower())
    save_json(path, data)
    print('added %d terms: %s' % (len(added), ', '.join(added)))
    if hidden:
        print('hidden %d terms (too generic to list on a page): %s' % (len(hidden), ', '.join(hidden)))


def cmd_set_terms(args):
    """改写全站术语表里已有词条的译法或显示与否：{"terms": [[英文, 中文, 是否显示], …]}。
    add-terms 从不覆盖，qa-terms 之后要统一某个词的写法时用这个；表里没有的英文词条也加进去。改完要 refresh。"""
    path = os.path.join(SHARED, 'glossary.json')
    data = load_json(path) or {'terms': []}
    have = {t[0].lower(): t for t in data['terms']}
    changed, added = [], []
    for t in (load_json(args.file) or {}).get('terms', []):
        t = list(t)
        old = have.get(t[0].lower())
        if old is None:
            data['terms'].append(t)
            have[t[0].lower()] = t
            added.append(t[0])
        elif old != t:
            old[:] = t
            changed.append(t[0])
    data['terms'].sort(key=lambda t: t[0].lower())
    save_json(path, data)
    print('set-terms: %d changed (%s), %d added (%s), %d terms in all' % (
        len(changed), ', '.join(changed), len(added), ', '.join(added), len(data['terms'])))


MD_LINK = re.compile(r'\[([^\]]*)\]\(([^)\s]+)\)')
NAV_EN = re.compile(r'\A\s*(?:next|previous|prev|back|up)\b[^:：]*[:：]\s*', re.I)
NAV_ZH = re.compile(r'\A\s*(?:下一页|上一页|下页|上页|返回|回到|目录)[^:：]{0,8}[:：]\s*')


def norm_ws(text):
    return re.sub(r'\s+', ' ', text).strip()


def cmd_qa_dup(args):
    """已完成页面的译文里“X（X）”这种括号内外重复的写法：zh-sub 把括号里的英文原词也替换掉之后留下的，如“GPU 委托（GPU 委托）”。
    只列出来，改法写进 zh-sub 的文件。做完一批替换、收尾时跑一遍。"""
    want = args.group.split(',') if args.group else None
    dup = re.compile(r'(\w[\w \-]{1,40}?)\s*（\s*\1\s*）')
    n = 0
    for p in load_pages()['pages']:
        pid = p['id']
        if state_of(pid) != 'done' or (want and p['group'] not in want):
            continue
        zh = read_zh(pid)
        for bid, typ, txt in read_blocks(pid):
            t = zh.get(bid) or ''
            for m in dup.finditer(t):
                n += 1
                print('%s %s | …%s…' % (pid, bid, t[max(0, m.start() - 20):m.end() + 20].replace('\n', ' ')))
    print('qa-dup: %d duplicated parentheticals' % n)
    sys.exit(1 if n else 0)


def cmd_qa_nav(args):
    """已完成页面里指向其他页面的链接，原文链接文字是目标页标题的（上一页 / 下一页、路线图里的章节名），
    译文里的链接文字应当是目标页 h1 的译文。列出不一致的地方；--fix 把它换成目标页 h1 的译文（保留前缀）后重新 finish。"""
    want = args.group.split(',') if args.group else None
    pages = [p for p in load_pages()['pages'] if not (want and p['group'] not in want)]
    state = {p['id']: state_of(p['id']) for p in pages}
    en_h1, zh_h1 = {}, {}
    for p in pages:
        pid = p['id']
        if state[pid] == 'done':
            h1 = [txt for _, typ, txt in read_blocks(pid) if typ == 'h1']
            if h1:
                en_h1[pid] = norm_ws(h1[0])
                zh_h1[pid] = title_zh_of(pid)
    rows, fixed = [], 0
    for p in pages:
        pid = p['id']
        if state[pid] != 'done':
            continue
        zh = read_zh(pid)
        new = dict(zh)
        for bid, typ, txt in read_blocks(pid):
            t = zh.get(bid)
            if not t or typ.startswith('code'):
                continue
            labels = {url: label for label, url in MD_LINK.findall(t)}
            for label, target in page_links(txt):
                if target not in zh_h1 or not zh_h1[target] or NAV_EN.sub('', label) != en_h1[target]:
                    continue
                url = BASE + target + '.html'
                got = labels.get(url)
                if got is None:
                    continue
                core = NAV_ZH.sub('', got)
                if core == zh_h1[target]:
                    continue
                rows.append((pid, bid, label, got, zh_h1[target]))
                if args.fix:
                    prefix = got[:len(got) - len(core)] if got.endswith(core) else ''
                    new[bid] = new[bid].replace('[%s](%s)' % (got, url), '[%s%s](%s)' % (prefix, zh_h1[target], url))
        if args.fix and any(new[b] != zh[b] for b in new):
            order = [bid for bid, _, _ in read_blocks(pid)]
            write_zh(pid, [(bid, new[bid]) for bid in order if bid in new])
            ok, lines = finish_page(pid, max_warn=0)
            fixed += 1
            if not ok:
                print('\n'.join(lines[:10]))
    for pid, bid, label, got, want_zh in rows:
        print('%s %s\n    原文链接: %s\n    现在译文: %s\n    目标页标题: %s' % (pid, bid, label, got, want_zh))
    print('qa-nav: %d link labels differ from the target page title%s' % (len(rows), ('; fixed on %d pages' % fixed) if args.fix else ''))


def page_links(text):
    """原文里的链接 -> [(文字, 页面id)]，只留指向本站其他页面的。"""
    return [(label, url[len(BASE):-5]) for label, url in MD_LINK.findall(text)
            if url.startswith(BASE) and url.endswith('.html')]


def cmd_refresh(args):
    """把已完成页面按当前术语表重建一遍（术语表加了词之后用）。只打印没通过的页面和汇总。"""
    want = args.group.split(',') if args.group else None
    pages = [p['id'] for p in load_pages()['pages']
             if state_of(p['id']) == 'done' and not (want and p['group'] not in want)]
    bad = []
    for pid in pages:
        ok, lines = finish_page(pid, max_warn=0)
        if not ok:
            bad.append(pid)
            print('\n'.join(lines[:12]))
    print('refresh: %d pages rebuilt, %d failed%s' % (len(pages), len(bad), (': ' + ', '.join(bad)) if bad else ''))
    sys.exit(1 if bad else 0)


def cmd_extras(args):
    """各页 work/glossary_extra.json 里有、全站术语表还没有的术语，写成 add-terms 能读的 json（--out），供人工筛过后并入。
    同一个英文有几种写法的，取用得最多的那种，并在输出里列出来。"""
    want = args.group.split(',') if args.group else None
    have = {en.lower() for en, zh, show in shared_glossary()}
    seen, n_pages = {}, 0
    for p in load_pages()['pages']:
        pid = p['id']
        if state_of(pid) != 'done' or (want and p['group'] not in want):
            continue
        extra = load_json(os.path.join(work_dir(pid), 'glossary_extra.json'), {}) or {}
        if extra.get('terms'):
            n_pages += 1
        for row in extra.get('terms', []):
            if row[0].lower() not in have:
                variants = seen.setdefault(row[0], {})
                variants[row[1]] = variants.get(row[1], 0) + 1
    terms, mixed = [], []
    for en, variants in sorted(seen.items(), key=lambda kv: kv[0].lower()):
        rank = sorted(variants.items(), key=lambda kv: -kv[1])
        terms.append([en, rank[0][0]])
        if len(rank) > 1:
            mixed.append('%s: %s' % (en, ' / '.join('%s x%d' % kv for kv in rank)))
    if args.out:
        save_json(args.out, {'terms': terms})
    print('extras: %d pages with glossary_extra, %d terms not in the shared glossary%s' % (
        n_pages, len(terms), (' -> ' + args.out) if args.out else ''))
    for line in mixed:
        print('  several zh: ' + line)


def cmd_scan_license(args):
    """在抓到的页面正文里找许可证声明（逐条列出，供人工判断各章节适用哪种许可）。"""
    want = args.group.split(',') if args.group else None
    pat = re.compile(r'[^.\n]*(?:licen[sc]e[ds]?|Apache|CC[ -]BY|copyright)[^.\n]*[.\n]?', re.I)
    seen = Counter()
    for p in load_pages()['pages']:
        if want and p['group'] not in want:
            continue
        path = os.path.join(raw_dir(p['id']), 'article.html')
        if not os.path.exists(path):
            continue
        raw = parse_with(RawArticle, path, page_url(p['id']))
        text = re.sub(r'\s+', ' ', ''.join(raw.out))
        for m in pat.finditer(text):
            s = m.group(0).strip()
            if 20 < len(s) < 400:
                seen[(p['group'], s)] += 1
    for (g, s), n in sorted(seen.items()):
        print('[%s] x%d  %s' % (g, n, s))
    print('%d distinct statements' % len(seen))


def render_progress(data, states):
    pages = data['pages']
    total_done = sum(1 for s in states.values() if s == 'done')
    out = ['# Vulkan Tutorial 翻译进度', '',
           '由 `python -I -X utf8 _tools/vt.py status --write` 生成于 %s，不要手改；要看最新进度重新运行它即可。' % now(), '',
           '源站点：%s （Khronos Vulkan® Tutorial，docs.vulkan.org）。' % BASE,
           '成品：每个页面目录下的 `index.html`，是自带样式的英中对照页；根目录的 `index.html` 是全部页面的总目录。', '',
           '## 概况', '', '已完成 **%d / %d** 页。' % (total_done, len(pages)), '',
           '| 分组 | 作者 / 许可证 | 页数 | 已抓取 | 已准备 | 翻译中 | 完成 | 待译字符 |', '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for g in GROUPS:
        ps = [p for p in pages if p['group'] == g['key']]
        c = Counter(states[p['id']] for p in ps)
        chars = sum(prepare_chars(p['id']) for p in ps if states[p['id']] in ('ready', 'part'))
        out.append('| %s（%s） | %s / %s | %d | %d | %d | %d | %d | %d |' % (
            g['zh'], g['en'], g['author'], g['license'], len(ps),
            c.get('raw', 0) + c.get('ready', 0) + c.get('part', 0) + c.get('done', 0),
            c.get('ready', 0), c.get('part', 0), c.get('done', 0), chars))
    out += ['', '## 目录结构', '',
            '```',
            'translations/vulkan-tutorial/',
            '├── PROGRESS.md          本文件：进度表和续作说明',
            '├── pages.json           页面清单（id、分组、标题、许可证）',
            '├── index.html           总目录：链接到各页译文',
            '├── _shared/             nav.json（站点导航树）、glossary.json（全站术语表）、NOTES.md（译者须知）、',
            '│                       site-nav.css / site-nav.js / site-nav-data.js（全站目录侧边栏的样式、行为、数据）、sections_zh.json（章节的中文名）',
            '├── _tools/              vt.py（本工具）、receiver.py（接收浏览器抓取的页面和图片）、crawl-snippet.md、media-snippet.md、',
            '│                       grep_terms.py（查全站术语表）、show_block.py（看一个块的原文和译文）、',
            '│                       grep_zh.py / count_zh.py / pairs_zh.py（在译文里查某种写法、数多数派、看某个英文词被译成了什么）',
            '├── _media/              页面里的图片（每张一个目录，manifest.json 登记原地址和校验值），不可信数据，只读',
            '├── _attachments/        页面链接的示例代码、着色器源文件等（每个文件一个目录，manifest.json 登记原地址和校验值），不可信数据，只读',
            '├── _raw/<页面id>/       抓取到的原始 HTML，不可信数据，只读',
            '└── <页面id>/           一页的成品：index.html + work/（source.md、meta.json、blocks.txt、zh/ 译文）',
            '```', '',
            '页面 id 就是站点里的相对路径，例如 `03_Drawing_a_triangle/00_Setup/00_Base_code`。', '',
            '## 怎么续作', '',
            '1. **看进度**：`python -I -X utf8 _tools/vt.py status`。',
            '2. **抓取**：docs.vulkan.org 挡命令行下载，只能在应用内浏览器里逐页打开后把正文 POST 给本地接收程序。',
            '   先启动 `_tools/receiver.py`（参数见文件开头），再按 `_tools/crawl-snippet.md` 里的脚本抓；',
            '   要抓的地址由接收程序的 `/next` 接口给出（`vt.py crawl-list`）。',
            '3. **准备**：`python -I -X utf8 _tools/vt.py prepare-all <组名>`，每页做转换、核对、分块、冻结、预检。',
            '   输出里 `verify ok` 表示：生成页面里的原文和抓到的原文逐词一致，代码块的先后、正文的位置和原文一致，',
            '   图片、链接地址、图注一致。出现 `verify DIFF` 或 `precheck FAILED` 的页面用 `vt.py verify <页面id>` 看明细，',
            '   `vt.py rehearse <页面id>` 可以不动页面目录试转换，人工确认后再翻译。',
            '   转换结果变了、而页面已经有译文时：`vt.py prepare <页面id> --remap` 会重新分块，并按原文把旧译文对到新的块号上，',
            '   对不上的块（被拆开或并过的）列出来人工补译：写成 `work/fix.json`（`{"b015": "译文"}`）后 `vt.py fill <页面id> <fix.json>`。',
            '4. **翻译**：按 `_shared/NOTES.md` 的约定，对照 `<页面id>/work/blocks.txt` 把译文写进 `work/zh/*.txt`。',
            '5. **收尾**：`python -I -X utf8 _tools/vt.py finish <页面id>`，通过后写 `work/.done` 和 `work/blocks.done.txt`',
            '   （后者是译文当初对着翻译的分块清单，重映射要用）。状态行里的 `图片 本地 N，外链 M`、`附件 本地 N，外链 M`：外链是还链接原网站的个数。',
            '   页面左侧的全站目录侧边栏是 `finish` 的最后一步加进成品的（`inject_sidenav`）：样式和行为在 `_shared/site-nav.css`、`site-nav.js`，',
            '   数据在 `site-nav-data.js`（`status --write`、`set-titles` 会重新生成），章节的中文名在 `_shared/sections_zh.json`。只改样式或行为不用重建页面。',
            '6. **图片和附件**：成品页面里的图片指向本地文件 `_media/<地址哈希>/<文件名>`，示例代码、着色器源文件的下载链接指向',
            '   `_attachments/<地址哈希>/<文件名>`，`finish` 自动改写，离线打开也有图、也能点开代码。',
            '   `vt.py media-status`、`vt.py attachment-status` 看进度；页面引用了还没取回的文件时，按 `_tools/media-snippet.md` 在应用内浏览器里取回，再 `vt.py refresh`。',
            '   站点正文里没有嵌入的视频，只有 3 个指向 YouTube 的外链，保留为链接。',
            '   原网站上有 11 个示例代码链接本身是坏的（`_attachments/simple_engine/*.cpp` 返回 404），只能保留为原链接。',
            '   收尾时跑一遍 `vt.py check-links`：成品页面里指向本地图片、附件的相对地址应当全部存在。',
           '7. **术语统一**：`vt.py add-terms <json>` 往全站术语表里加词；`vt.py qa-terms` 列出各页译文里和术语表不一致的地方；',
           '   `vt.py set-terms <json>` 改写已有词条的译法（或把太泛的词改成不显示）；`vt.py zh-sub <json>` 对译文做统一替换，',
           '   每条都带上原文正则；同一个英文词在不同课程里译法不同的（downsample：图形“降采样”、机器学习“下采样”）还要列出页面，',
           '   `"no_code": true` 不动代码块；做完一批替换跑 `vt.py qa-dup`（查“X（X）”这种括号内外重复的残留）；',
           '   `vt.py refresh` 把所有已完成页面按当前术语表重建一遍。',
           '8. **更新进度**：`python -I -X utf8 _tools/vt.py status --write`。', '',
            '`source.md` 冻结后不要再改；确需修改就改完重新 `prepare --force` 并逐块核对译文位置。', '',
            '## 转换前的预处理', '',
            '转换调用的是 webpage-translator skill 自带的 `html_to_md.py`，那个脚本没有改动。它的取舍会丢或挪动这个站点上的内容，',
            '所以 `vt.py` 先对抓到的 HTML 的副本做预处理（见 `vt.py` 里的 `Sanitizer`、`fix_math`、`fix_lists`、`fix_dl`、`fix_source_md`）：', '',
            '1. 代码里的注释会被当成站点杂物删掉（class 名里的 comment 命中了它的过滤正则）：改个 class 名。',
            '2. 提示块（Note、Warning…）的排版表会被当成真表格：拆掉，只留正文。',
            '3. id 或 class 里带 navigation、share、menu、hidden 的标题会被误删：先做上标记保住它。',
            '4. 代码块旁的语言标签和复制按钮：删掉，生成页面自带代码栏。',
            '5. 列表项里的代码块、表格会被挪到整个列表后面，顺序还是乱的：按原文顺序拆开列表，编号用 `start` 续上。',
            '6. 定义列表的 dd 里的段落、列表会被并成一行：把 dd 换成它里面的各个块。',
            '7. article 里没有 h1 的页面会被安上浏览器标签页的标题（“Untitled :: Vulkan Documentation Project”）：用站点导航里的名字补一个。',
            '8. 上游有个外链写成了 `#https://…`：去掉多出来的 `#`。',
            '9. 正文里的字面方括号、落单的星号会让 skill 的 `build.py` 报 stray Markdown marker：转换之后加上反斜杠转义（`\\[`、`\\]`、`\\*`），译文里照抄。',
            '10. MathJax 渲染的公式（`<svg role="img">`，机器学习等课程里 29 个页面共 259 个）会被整个丢掉：换成写成行内代码的占位符 `⟦LaTeX 源码⟧`，',
            '    译者照抄；`build.py` 的 build、check 照常对着占位符文本，之后 `vt.py` 把它换回公式图形（`fix_math`、`restore_math`）。',
            '    独占一行的公式是只含占位符的块，`finish` 自动照抄到 `work/zh/00_formula.txt`，不用手翻；核对项里多了一条“公式个数与源码一致”。', '',
            '`build.py check` 还会在整页 HTML 里找 `{{` 当作残留的模板占位符，代码里的 C++ 聚合初始化也会命中；',
            '`vt.py finish` 只在页面里的 `{{` 全都位于代码块里时把这一条当作误报放行，其余问题照常算失败。', '',
            '## 逐页状态', '']
    for g in GROUPS:
        ps = [p for p in pages if p['group'] == g['key']]
        out += ['### %s（%s）' % (g['zh'], g['en']), '',
                '| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |', '| --- | --- | --- | --- | ---: | ---: |']
        for p in ps:
            pid = p['id']
            n = len(blocks_of(pid)) or ''
            chars = prepare_chars(pid) or ''
            out.append('| %s | `%s` | %s | %s | %s | %s |' % (
                STATE[states[pid]], pid, p.get('title_en') or p['label'], p.get('title_zh') or '', n, chars))
        out.append('')
    return '\n'.join(out)


# ---------------------------------------------------------------- 全站目录侧边栏
# 每个成品页面左侧的整站目录（课程 → 章节 → 页面），取代原来只列本页小节的目录。skill 的模板里没有这个部件，
# 所以和换公式、改图片路径一样，放在 build.py 的 check 之后往成品里加（inject_sidenav）：顶栏一个按钮、layout 里一个
# <aside class="snav">、共享的样式和脚本各一个标签。树是 site-nav.js 在页面里画的，数据在 site-nav-data.js
# （write_sidenav_data 生成），页面自己因此只多几百字节。

SNAV_FILES = ('site-nav.css', 'site-nav-data.js', 'site-nav.js')     # 都在 _shared/ 下
SNAV_TOGGLE = ('<button type="button" class="snav-toggle" id="snav-toggle" aria-expanded="false" aria-controls="snav" title="全站目录 / Contents">'
               '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
               '<path d="M4 5h16v14H4zM9 5v14"/></svg></button>\n')


def site_tree(data=None):
    """整站的目录树，顺序是站点导航里的顺序：[{'key', 'zh', 'en', 'n', 'children': {…}}, …]，每一项是一门课程。
    children 里带 id 的是页面，带 en 的是章节（章节还可以有 children）。层级取自页面 id 的目录部分（就是网站上的路径），
    目录名对应导航里的哪个名字由各页自己的 section 对出来。不直接用 section：基础教程的导航数据不全
    （“基础代码”没有章节，“简介”排在“呈现”后面），按路径来才对；别的课程两种做法结果一样。"""
    pages = (data or load_pages())['pages']
    groups = {g['key']: g for g in GROUPS}
    votes = {}
    for p in pages:
        sec, dirs = list(p.get('section') or []), p['id'].split('/')[:-1]
        if sec and len(sec) <= len(dirs):
            for dn, sn in zip(dirs[len(dirs) - len(sec):], sec):
                votes.setdefault(dn, Counter())[sn] += 1
    names = {dn: c.most_common(1)[0][0] for dn, c in votes.items()}
    named = load_json(os.path.join(SHARED, 'sections_zh.json'), {}) or {}
    prefixes = Counter()               # 章节的中文名：各页标题是“章节名：页名”形式时，中文名里冒号前面的部分
    for p in pages:
        sec, en, zh = list(p.get('section') or []), p.get('title_en') or '', p.get('title_zh') or ''
        if sec and re.match(re.escape(sec[-1]) + r'\s*[:：]\s', en) and '：' in zh:
            prefixes[(p['group'], sec[-1], zh.split('：')[0])] += 1
    chapter_zh = lambda gkey, en: named.get('%s|%s' % (gkey, en)) or next(   # noqa: E731
        (zh for g, name, zh in prefixes if g == gkey and name == en), '')
    tree = [dict(key=g['key'], zh=g['zh'], en=g['en'], n=0, children={}) for g in GROUPS]
    top = {t['key']: t for t in tree}
    for p in pages:
        g = groups[p['group']]
        node = top[p['group']]
        node['n'] += 1
        dirs = p['id'].split('/')[:-1]
        skip = len(g['prefix'].split('/')) - 1 if g.get('prefix') else 0       # 进阶课程路径开头的目录就是课程自己
        for dn in dirs[skip:]:
            ch = node['children'].get(dn)
            if ch is None:
                en = names.get(dn) or dn
                ch = node['children'][dn] = dict(en=en, zh=chapter_zh(p['group'], en), n=0, children={})
            node = ch
            node['n'] += 1
        zh, en = p.get('title_zh') or '', p.get('title_en') or p['label']
        if 'en' in node and zh and en:
            # 标题以“章节名：”开头时，在章节下面只显示后面那部分（“引擎架构：简介”→“简介”）；两种语言的标题都对得上才去
            head = re.escape(node['en']) + r'\s*[:：]\s*'
            m = re.match(re.escape(node['zh'] + '：') + '(.+)$', zh) if node['zh'] else None
            if m and re.match(head, en, re.I):
                zh, en = m.group(1), re.sub(head, '', en, count=1, flags=re.I)
        node['children'][p['id']] = dict(id=p['id'], zh=zh or en, en=en)
    return tree


def write_sidenav_data(data=None):
    """把目录树写成 _shared/site-nav-data.js（侧栏脚本读的数据）。标题变了之后要重新生成：status --write 和 set-titles 会调。"""
    def pack(node):
        out = {'zh': node['zh'], 'en': node['en']}
        if 'id' in node:
            out['id'] = node['id']
            return out
        if 'key' in node:
            out['key'] = node['key']
        out['n'] = node['n']
        out['children'] = [pack(c) for c in node['children'].values()]
        return out
    tree = site_tree(data)
    body = json.dumps({'groups': [pack(t) for t in tree]}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    with open(os.path.join(SHARED, SNAV_FILES[1]), 'w', encoding='utf-8', newline='\n') as f:
        f.write('// 由 translations/vulkan-tutorial/_tools/vt.py 生成（status --write），不要手改：全站目录侧边栏的数据，\n'
                '// 课程 → 章节 → 页面，顺序是站点导航里的顺序。读它的是同目录的 site-nav.js。\n'
                '// SPDX-License-Identifier: MIT\nwindow.SNAV_DATA = ' + body + ';\n')
    return sum(t['n'] for t in tree)


def sidenav_markup(cur, root, toc=''):
    """-> (顶栏按钮, <aside class="snav">)。cur 是当前页 id（总目录页是空串），root 是到根目录的相对路径（若干个 ../）。
    toc 是页面自己的小节目录（skill 生成的 #toc）：放在 aside 里，脚本运行后会被挪到当前页那一项下面；
    脚本没有运行时，侧栏里就只有回总目录的链接和它。"""
    e = html.escape
    aside = ('<aside class="snav" id="snav" aria-label="全站目录" data-cur="%s" data-root="%s">\n'
             '<p class="snav-home"><a href="%sindex.html">Khronos Vulkan® 教程 · 总目录</a></p>\n%s\n</aside>\n'
             % (e(cur, quote=True), e(root, quote=True), e(root, quote=True), toc))
    return SNAV_TOGGLE, aside


def inject_sidenav(pid, built):
    """把全站目录侧边栏挂到成品页面上（finish 的最后一步，在 check 之后）：页面自己的小节目录挪进 <aside class="snav">，
    layout 加上 has-snav 类（样式据此改成“侧栏 + 正文”两栏），顶栏最前面加窄屏用的按钮，再挂上共享的样式和脚本。"""
    with open(built, encoding='utf-8') as f:
        page = f.read()
    root = '../' * (pid.count('/') + 1)
    m = re.search(r'<nav class="toc" id="toc"[^>]*>.*?</nav>', page, re.S)
    toc = ''
    if m:
        # 去掉容器的 toc 类：skill 给它写的“吸顶、窄屏时整宽下拉”都是冲这个类来的，挪进侧栏后不要再生效（里面的 .toc-link 不动）
        toc = m.group(0).replace('<nav class="toc" id="toc"', '<nav class="snav-page" id="toc"', 1)
        page = page[:m.start()] + page[m.end():]
    toggle, aside = sidenav_markup(pid, root, toc)
    page, n = re.subn(r'<div class="layout( no-toc)?">', lambda _: '<div class="layout has-snav">\n' + aside, page, count=1)
    if n != 1:
        fail('%s: layout container not found in the built page (the skill template changed?)' % pid)
    page = page.replace('<div class="topbar-inner">', '<div class="topbar-inner">\n' + toggle, 1)
    page = page.replace('</head>', '<link rel="stylesheet" href="%s_shared/%s">\n</head>' % (root, SNAV_FILES[0]), 1)
    page = page.replace('</body>', '<div class="snav-backdrop" id="snav-backdrop"></div>\n'
                        '<script src="%s_shared/%s"></script>\n<script src="%s_shared/%s"></script>\n</body>'
                        % (root, SNAV_FILES[1], root, SNAV_FILES[2]), 1)
    with open(built, 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)


# 总目录页自己的样式：正文部分和以前一样，顶栏、两栏布局照着 skill 的页面写（侧栏和按钮的样式在 _shared/site-nav.css 里）
INDEX_CSS = (
    ':root{color-scheme:light dark;--fg:#1f2328;--muted:#59636e;--accent:#a41e22;--accent-soft:#fbebeb;--border:#d1d9e0;--bg:#fff;'
    '--bg-soft:#f3f4f6;--bg-top:#ffffffee;--link:#0b5cad;--shadow:0 6px 24px rgba(0,0,0,.22)}'
    '@media (prefers-color-scheme:dark){:root{--fg:#e6edf3;--muted:#9198a1;--accent:#f06a6e;--accent-soft:#2a1719;--border:#30363d;--bg:#0d1117;'
    '--bg-soft:#161b22;--bg-top:#0d1117ee;--link:#7dabf8;--shadow:0 6px 24px rgba(0,0,0,.5)}}'
    '*{box-sizing:border-box}body{margin:0;font:16px/1.65 system-ui,"Segoe UI","Microsoft YaHei",sans-serif;color:var(--fg);background:var(--bg);'
    '-webkit-font-smoothing:antialiased}'
    '.topbar{position:sticky;top:0;z-index:40;height:58px;background:var(--bg-top);-webkit-backdrop-filter:saturate(1.4) blur(10px);'
    'backdrop-filter:saturate(1.4) blur(10px);border-bottom:1px solid var(--border)}'
    '.topbar-inner{height:58px;margin:0 auto;padding:0 24px;display:flex;align-items:center;gap:12px}'
    '.brand{margin-right:auto;color:var(--fg);font-weight:650;text-decoration:none;white-space:nowrap}.brand:hover{color:var(--accent);text-decoration:none}'
    '.brand small{font-weight:400;color:var(--muted)}'
    '.layout{margin:0 auto;padding:0 24px;display:grid;grid-template-columns:300px minmax(0,1fr);gap:40px}'
    '.content{min-width:0;max-width:880px;padding:26px 0 90px}'
    'a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}'
    'h1{font-size:1.6rem;margin:.3em 0}h1 small,h2 small{font-weight:400;color:var(--muted)}h1 small{font-size:1rem}'
    'h2{font-size:1.2rem;margin:1.8em 0 .4em;border-bottom:1px solid var(--border);padding-bottom:.2em}h2 small{font-size:.85rem}'
    'ul{padding-left:1.4rem;margin:.2em 0}li{margin:.15em 0}.chapter{list-style:none;margin-top:.5em;font-weight:600}.chapter > ul{margin-top:.15em;font-weight:400}'
    '.en{font-size:.9em;margin-left:.4em;color:var(--muted)}.todo .en{display:none}.todo small{color:var(--muted)}'
    '.meta{font-size:.85em;margin:.1em 0 .6em;color:var(--muted)}'
    '.summary b{font-size:1.5rem}.summary small{font-size:1rem;color:var(--muted)}'
    '@media (max-width:640px){.topbar-inner{padding:0 12px;gap:8px}.layout{padding:0 16px}}'
    '@media print{.topbar{display:none}.layout{display:block}}'
)


def render_index(data, states):
    """总目录页：和各页同样的布局（顶栏 + 全站目录侧边栏 + 正文）。正文按课程、章节列出全部页面：已完成的是对照页的链接，其余链接到原文。"""
    done = sum(1 for s in states.values() if s == 'done')
    chars = sum(prepare_chars(p['id']) for p in data['pages'] if states[p['id']] != 'done')
    e = html.escape

    def item(node):
        if 'id' in node:
            st = states[node['id']]
            if st == 'done':
                return '<li><a href="%s/index.html">%s</a> <span class="en">%s</span></li>' % (e(node['id']), e(node['zh']), e(node['en']))
            return '<li class="todo"><a href="%s">%s</a> <small>%s</small></li>' % (e(page_url(node['id'])), e(node['en']), e(STATE[st]))
        return '<li class="chapter">%s<ul>%s</ul></li>' % (e(node['zh'] or node['en']), ''.join(item(c) for c in node['children'].values()))

    toggle, aside = sidenav_markup('', '', '')
    css, data_js, js = ['_shared/' + f for f in SNAV_FILES]
    out = ['<!DOCTYPE html>', '<html lang="zh-CN" data-lang="tgt">', '<head>', '<meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>Khronos Vulkan® 教程 · 英中对照版</title>',
           '<style>', INDEX_CSS, '</style>', '<link rel="stylesheet" href="%s">' % css, '</head>', '<body>',
           '<header class="topbar"><div class="topbar-inner">', toggle,
           '<a class="brand" href="index.html">Khronos Vulkan® 教程 <small>英中对照版</small></a>', '</div></header>',
           '<div class="layout has-snav">', aside,
           '<main class="content" id="content">',
           '<h1>Khronos Vulkan® 教程 <small>英中对照版</small></h1>',
           '<p>原文：<a href="%s">docs.vulkan.org/tutorial/latest</a>。每页都是自带样式的英中对照页：默认显示英文，单击段落展开中文，右上角可切换语言；'
           '左侧是全站的目录。进度和续作方法见 <a href="PROGRESS.md">PROGRESS.md</a>。</p>' % e(BASE),
           '<p class="summary"><b>%d</b><small> / %d 页已完成，剩余约 %s 万字符待译</small></p>' % (done, len(data['pages']), '%.1f' % (chars / 10000.0)),
           '']
    def ids(node):
        return [node['id']] if 'id' in node else [i for c in node['children'].values() for i in ids(c)]

    tree = site_tree(data)
    for node in tree:
        members = ids(node)
        g = next(x for x in GROUPS if x['key'] == node['key'])
        out.append('<h2 id="%s">%s <small>%s · %d / %d</small></h2>' % (
            g['key'], e(g['zh']), e(g['en']), sum(1 for i in members if states[i] == 'done'), len(members)))
        out.append('<p class="meta">作者 %s · 许可证 %s</p>' % (e(g['author']), e(g['license'])))
        out.append('<ul>%s</ul>' % ''.join(item(c) for c in node['children'].values()))
    out += ['</main>', '</div>', '<div class="snav-backdrop" id="snav-backdrop"></div>',
            '<script src="%s"></script>' % data_js, '<script src="%s"></script>' % js, '</body>', '</html>', '']
    return '\n'.join(out)


# ---------------------------------------------------------------- 入口

def main():
    ap = argparse.ArgumentParser(description='Vulkan Tutorial 翻译工程工具')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('inventory').set_defaults(fn=cmd_inventory)
    p = sub.add_parser('crawl-list')
    p.add_argument('group', nargs='?')
    p.set_defaults(fn=cmd_crawl_list)
    p = sub.add_parser('prepare')
    p.add_argument('id')
    p.add_argument('--force', action='store_true')
    p.add_argument('--remap', action='store_true',
                   help='转换结果变了的页面：重新分块后按原文把旧译文对到新的块号上，全部对上就直接 finish')
    p.set_defaults(fn=cmd_prepare)
    p = sub.add_parser('prepare-all')
    p.add_argument('group', nargs='?')
    p.add_argument('--force', action='store_true')
    p.add_argument('--verbose', action='store_true')
    p.set_defaults(fn=cmd_prepare_all)
    p = sub.add_parser('verify')
    p.add_argument('id')
    p.set_defaults(fn=cmd_verify)
    p = sub.add_parser('verify-all')
    p.add_argument('group', nargs='?')
    p.set_defaults(fn=cmd_verify_all)
    p = sub.add_parser('finish')
    p.add_argument('id')
    p.add_argument('--max-warn', default='60')
    p.set_defaults(fn=cmd_finish)
    p = sub.add_parser('fill')
    p.add_argument('id')
    p.add_argument('file')
    p.add_argument('--max-warn', default='60')
    p.set_defaults(fn=cmd_fill)
    p = sub.add_parser('qa-terms')
    p.add_argument('group', nargs='?')
    p.add_argument('--max-terms', default='40')
    p.add_argument('--max-examples', default='2')
    p.add_argument('--width', default='150')
    p.set_defaults(fn=cmd_qa_terms)
    p = sub.add_parser('zh-sub')
    p.add_argument('file')
    p.set_defaults(fn=cmd_zh_sub)
    p = sub.add_parser('status')
    p.add_argument('--write', action='store_true')
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser('set-titles')
    p.add_argument('file')
    p.set_defaults(fn=cmd_set_titles)
    p = sub.add_parser('scan-license')
    p.add_argument('group', nargs='?')
    p.set_defaults(fn=cmd_scan_license)
    p = sub.add_parser('scan-lists')
    p.add_argument('group', nargs='?')
    p.set_defaults(fn=cmd_scan_lists)
    p = sub.add_parser('rehearse')
    p.add_argument('id')
    p.add_argument('--max-lines', default='60')
    p.set_defaults(fn=cmd_rehearse)
    p = sub.add_parser('todo')
    p.add_argument('count', nargs='?', default='10')
    p.add_argument('group', nargs='?')
    p.set_defaults(fn=cmd_todo)
    p = sub.add_parser('add-terms')
    p.add_argument('file')
    p.set_defaults(fn=cmd_add_terms)
    p = sub.add_parser('set-terms')
    p.add_argument('file')
    p.set_defaults(fn=cmd_set_terms)
    p = sub.add_parser('refresh')
    p.add_argument('group', nargs='?')
    p.set_defaults(fn=cmd_refresh)
    p = sub.add_parser('extras')
    p.add_argument('group', nargs='?')
    p.add_argument('--out')
    p.set_defaults(fn=cmd_extras)
    p = sub.add_parser('qa-nav')
    p.add_argument('group', nargs='?')
    p.add_argument('--fix', action='store_true')
    p.set_defaults(fn=cmd_qa_nav)
    p = sub.add_parser('qa-dup')
    p.add_argument('group', nargs='?')
    p.set_defaults(fn=cmd_qa_dup)
    p = sub.add_parser('media-list')
    p.add_argument('--all', action='store_true')
    p.set_defaults(fn=cmd_media_list)
    p = sub.add_parser('media-status')
    p.add_argument('--max-rows', default='40')
    p.set_defaults(fn=cmd_media_status)
    p = sub.add_parser('attachment-list')
    p.add_argument('--all', action='store_true')
    p.set_defaults(fn=cmd_attachment_list)
    p = sub.add_parser('attachment-status')
    p.add_argument('--max-rows', default='40')
    p.set_defaults(fn=cmd_attachment_status)
    p = sub.add_parser('check-links')
    p.add_argument('group', nargs='?')
    p.set_defaults(fn=cmd_check_links)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    args.fn(args)


if __name__ == '__main__':
    main()
