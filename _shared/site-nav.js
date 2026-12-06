/* 全站目录侧边栏的行为。SPDX-License-Identifier: MIT
   vt.py 在每个页面里放了 <aside class="snav" id="snav" data-cur="当前页 id" data-root="到根目录的相对路径">；
   这里用 site-nav-data.js 的数据（window.SNAV_DATA，由 vt.py status --write 生成）画出整站的课程 / 章节 / 页面树：
   当前页高亮，页面自己的小节目录（#toc）挪到它下面；另有窄屏抽屉、过滤、记住展开过的课程。
   脚本没有运行时，侧栏里只剩 vt.py 放的回总目录的链接和本页的小节目录，页面照常可读。 */
(function () {
  const nav = document.getElementById('snav');
  const data = window.SNAV_DATA;
  if (!nav || !data || !Array.isArray(data.groups)) return;

  const body = document.body;
  const root = document.documentElement;
  const cur = nav.getAttribute('data-cur') || '';
  const base = nav.getAttribute('data-root') || '';
  const KEY = 'vulkan-tutorial.snav.open';
  const pageToc = document.getElementById('toc');
  const lang = () => root.getAttribute('data-lang') || 'src';

  const make = (tag, cls, parent) => {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (parent) parent.appendChild(el);
    return el;
  };
  // 两种语言的文字各占一个 span，显示哪一种由页面的 data-lang 决定（见 site-nav.css）
  const label = (parent, zhText, enText) => {
    const box = make('span', 'snav-label', parent);
    const t = make('span', 'tgt', box);
    t.lang = 'zh-CN';
    t.textContent = zhText || enText;
    const s = make('span', 'src', box);
    s.lang = 'en';
    s.textContent = enText;
    return box;
  };
  const link = (parent, href) => {
    const a = make('a', '', parent);
    a.href = base + href;
    return a;
  };

  // ---------- 画树 ----------
  const holds = (node) => node.children.some((c) => c.id === cur || (!c.id && holds(c)));
  let current = null;
  const buildBox = (node, parent, path) => {
    const box = make('details', 'snav-box', parent);
    box.setAttribute('data-key', (node.key ? 'g:' : 'c:') + (node.key || path.join('/')));
    const isCur = holds(node);                       // 当前页所在的课程和章节先展开
    if (isCur) {
      box.open = true;
      box.setAttribute('data-init-open', '');
    }
    const sum = make('summary', '', box);
    label(sum, node.zh, node.en);
    if (node.key) make('small', 'snav-n', sum).textContent = String(node.n);
    const ul = make('ul', '', box);
    node.children.forEach((child) => {
      if (child.id) {
        const li = make('li', 'snav-item', ul);
        li.setAttribute('data-search', ((child.zh || '') + ' ' + child.en).toLowerCase());
        const a = link(li, child.id + '/index.html');
        label(a, child.zh, child.en);
        if (child.id === cur) {
          li.classList.add('cur');
          a.setAttribute('aria-current', 'page');
          current = li;
        }
      } else {
        buildBox(child, make('li', 'snav-node', ul), path.concat(child.en));
      }
    });
  };

  nav.textContent = '';                              // 里面原本是 vt.py 放的兜底链接和本页的小节目录（后者已经拿在 pageToc 里）
  const head = make('div', 'snav-head', nav);
  const row = make('div', 'snav-home-row', head);
  const home = link(row, 'index.html');
  home.className = 'snav-home';
  label(home, 'Khronos Vulkan® 教程', 'Khronos Vulkan® Tutorial');
  const closeBtn = make('button', 'snav-close', row);
  closeBtn.type = 'button';
  closeBtn.textContent = '✕';
  const filter = make('input', 'snav-filter', head);
  filter.type = 'search';
  filter.autocomplete = 'off';
  const count = make('span', 'snav-count', head);
  const tree = make('nav', 'snav-tree', nav);
  const top = make('ul', '', tree);
  data.groups.forEach((g) => buildBox(g, make('li', 'snav-node', top), [g.key]));   // 章节的键带上课程，不同课程里的同名章节才不混
  if (pageToc) (current || nav).appendChild(pageToc); // 本页的小节目录挂在当前页这一项下面

  // ---------- 展开状态：当前页所在的先展开，其余记住上次展开过的 ----------
  let saved = [];
  try {
    saved = JSON.parse(localStorage.getItem(KEY) || '[]');
  } catch (e) { /* 隐私模式下读不了：这次不记 */ }
  const openKeys = new Set(Array.isArray(saved) ? saved.filter((k) => typeof k === 'string') : []);
  const items = Array.from(nav.querySelectorAll('.snav-item'));
  const boxes = Array.from(nav.querySelectorAll('.snav-box'));
  const keyOf = (box) => box.getAttribute('data-key') || '';

  // ---------- 过滤：按中文或英文标题找页面，有命中的课程全部展开 ----------
  const run = () => {
    const q = filter.value.trim().toLowerCase();
    const l = lang();
    let n = 0;
    items.forEach((li) => {
      const hit = !q || li.getAttribute('data-search').includes(q);
      li.hidden = !hit;
      if (hit) n++;
    });
    boxes.forEach((box) => {
      box.hidden = !!q && !box.querySelector('.snav-item:not([hidden])');
      box.open = q ? true : box.hasAttribute('data-init-open') || openKeys.has(keyOf(box));
    });
    count.textContent = !q ? '' : l === 'src' ? n + (n === 1 ? ' page' : ' pages') : l === 'tgt' ? n + ' 个页面' : n + ' 个页面 / ' + n + ' pages';
  };
  filter.addEventListener('input', run);
  nav.addEventListener('toggle', (e) => {             // toggle 不冒泡，用捕获
    const box = e.target;
    if (!box.classList || !box.classList.contains('snav-box') || filter.value.trim()) return;
    // 当前页所在的课程和章节每次都展开（data-init-open），不算用户的选择：不然刚加载时它们触发的 toggle 也会被记下来
    boxes.forEach((b) => {
      if (b.hasAttribute('data-init-open')) return;
      if (b.open) openKeys.add(keyOf(b)); else openKeys.delete(keyOf(b));
    });
    try {
      localStorage.setItem(KEY, JSON.stringify(Array.from(openKeys)));
    } catch (err) { /* 同上 */ }
  }, true);

  // ---------- 窄屏：按钮开关，从左侧滑出 ----------
  const toggle = document.getElementById('snav-toggle');
  const backdrop = document.getElementById('snav-backdrop');
  const setOpen = (open) => {
    body.classList.toggle('snav-open', open);
    if (toggle) toggle.setAttribute('aria-expanded', String(open));
  };
  if (toggle) toggle.addEventListener('click', () => setOpen(!body.classList.contains('snav-open')));
  closeBtn.addEventListener('click', () => setOpen(false));
  if (backdrop) backdrop.addEventListener('click', () => setOpen(false));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && body.classList.contains('snav-open')) setOpen(false);
  });
  nav.addEventListener('click', (e) => {              // 点了本页的小节（#锚点）时收起抽屉，不然盖住正文
    const a = e.target.closest('a');
    if (a && a.getAttribute('href').charAt(0) === '#') setOpen(false);
  });
  window.addEventListener('pageshow', () => setOpen(false));   // 从别的页面后退回来时不该还开着

  // ---------- 界面文字跟着语言模式走 ----------
  const texts = () => {
    const l = lang();
    filter.placeholder = l === 'src' ? 'Filter pages…' : l === 'tgt' ? '过滤页面…' : '过滤页面 / Filter…';
    filter.setAttribute('aria-label', filter.placeholder);
    filter.lang = l === 'both' ? '' : l === 'src' ? 'en' : 'zh-CN';
    tree.setAttribute('aria-label', l === 'src' ? 'All pages' : '全站目录');
    nav.setAttribute('aria-label', tree.getAttribute('aria-label'));
    closeBtn.setAttribute('aria-label', l === 'src' ? 'Close' : '关闭');
    closeBtn.title = closeBtn.getAttribute('aria-label');
    if (toggle) toggle.title = l === 'src' ? 'All pages' : '全站目录 / Contents';
    run();
  };
  texts();
  new MutationObserver(texts).observe(root, { attributes: true, attributeFilter: ['data-lang'] });

  // ---------- 当前页滚到侧栏的可见范围里（只滚侧栏自己，不动页面） ----------
  if (current) {
    const r = current.getBoundingClientRect();
    const n = nav.getBoundingClientRect();
    if (r.top < n.top || r.bottom > n.bottom) nav.scrollTop += r.top - n.top - n.height / 3;
  }
})();
