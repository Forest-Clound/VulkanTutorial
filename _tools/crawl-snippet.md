# 抓取脚本（在应用内浏览器里逐页取正文）

docs.vulkan.org 有 Cloudflare 验证：命令行下载返回验证页，页面内的 `fetch()` 也是 403，只有真实的标签页导航能通过。
所以抓取方式是：浏览器逐页打开，从实时 DOM 取出 `<article>`，在页面里 POST 给本地接收程序，由它写盘。
正文不经过对话。

## 1. 启动接收程序（后台运行）

```bash
python -I -X utf8 "<ROOT>/_tools/receiver.py" --root "<ROOT>" --port 8766 --token <任意随机串> --origin https://docs.vulkan.org
```

用 `curl http://127.0.0.1:8766/ping?token=<token>` 确认它在。抓完停掉它。

## 2. 在浏览器工具里运行下面的脚本

前提：应用内浏览器里已经打开一个 `https://docs.vulkan.org/tutorial/latest/…` 的标签页（先手动通过 Cloudflare 验证）。
每次调用最多 120 秒，`COUNT` 按 40 左右设（约每页 1.5–2 秒）；脚本自带时间预算，到点会停在某一页之前。
反复运行直到 `remainingBefore` 为 0。要抓哪一组由 `GROUP` 决定（`basic,rt,siggraph2026,engine,ai,compute,sync,gltf,ml,openxr`，逗号分隔；留空表示全部）。

```js
const browserPluginRoot =
  process.env.ZCODE_PLUGIN_ROOT ?? process.env.CLAUDE_PLUGIN_ROOT;
if (!browserPluginRoot) throw new Error("Browser plugin root is unavailable in the node_repl host");
const { join } = await import("node:path");
const { pathToFileURL } = await import("node:url");
const { setupBrowserRuntime } = await import(pathToFileURL(join(browserPluginRoot, "scripts", "browser-client.mjs")).href);
await setupBrowserRuntime({ globals: globalThis });

const TOKEN = "<token>", GROUP = "basic", COUNT = 40;
const browser = await agent.browsers.getForUrl("https://docs.vulkan.org/tutorial/latest/00_Introduction.html");
const tabs = await browser.tabs.list();
const info = tabs.find((t) => (t.url || "").startsWith("https://docs.vulkan.org/tutorial/"));
if (!info) throw new Error("no docs.vulkan.org tutorial tab is open");
const tab = await browser.tabs.get(info.id);
// 下一批要抓的地址由接收程序给出（vt.py crawl-list）
const batch = await tab.playwright.evaluate(async (a) => (
  await fetch("http://127.0.0.1:8766/next?token=" + a.token + "&group=" + encodeURIComponent(a.group) + "&count=" + a.count)
).json(), { token: TOKEN, group: GROUP, count: COUNT });
const log = [];
const deadline = Date.now() + 108000;
for (const url of batch.urls) {
  if (Date.now() > deadline) { log.push({ error: "time budget reached, stopped before this page" }); break; }
  const t0 = Date.now();
  const row = {};
  try {
    await tab.goto(url);
    await tab.playwright.waitForLoadState({ state: "domcontentloaded" });
    let ready = false;
    for (let i = 0; i < 30 && !ready; i++) {          // 偶尔会先出 Cloudflare 验证页，等正文出现
      ready = await tab.playwright.evaluate(() => !!document.querySelector("article"));
      if (!ready) await tab.playwright.waitForTimeout(800);
    }
    if (!ready) { row.error = "article not found"; log.push(row); break; }
    const up = await tab.playwright.evaluate(async (token) => {
      const article = document.querySelector("article");
      const id = location.pathname.replace("/tutorial/latest/", "").replace(/\.html$/, "");
      const norm = article.textContent.replace(/\s+/g, " ").trim();
      const digest = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(norm))))
        .map((b) => b.toString(16).padStart(2, "0")).join("");
      const payload = {
        id, url: location.href, finalUrl: location.href, httpStatus: 200, title: document.title,
        h1: article.querySelector("h1") ? article.querySelector("h1").textContent.trim() : null,
        article: article.outerHTML, textLength: norm.length, textSha256: digest, fetchedAt: new Date().toISOString(),
      };
      const r = await fetch("http://127.0.0.1:8766/upload?token=" + token, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
      });
      return { id, h1: payload.h1, chars: payload.article.length, text: payload.textLength, up: (await r.json()).status };
    }, TOKEN);
    Object.assign(row, { id: up.id, kb: Math.round(up.chars / 1024), text: up.text, up: up.up, h1: up.h1, ms: Date.now() - t0 });
  } catch (e) {
    row.error = String((e && e.message) || e).slice(0, 240);
    log.push(row);
    break;
  }
  log.push(row);
  if (row.up !== "ok" && row.up !== "exists") break;
  await tab.playwright.waitForTimeout(700);            // 放慢节奏
}
nodeRepl.write(JSON.stringify({ remainingBefore: batch.remaining, attempted: log.length }) + "\n" +
  log.map((r) => (r.id || "?") + " | " + (r.error ? "ERROR " + r.error : r.up + " | " + r.kb + " KB | text " + r.text + " | " + r.ms + " ms | h1: " + r.h1)).join("\n"));
```

第一次导航可能要等十几秒的 Cloudflare 验证，之后都不用。每个页面落在 `_raw/<页面id>/article.html`，
同时写入 `meta.json`（原文地址、h1、正文长度、正文 SHA-256、抓取时间）。已存在的页面不会覆盖（返回 `exists`）。

## 3. 抓完

```bash
python -I -X utf8 "<ROOT>/_tools/vt.py" prepare-all <组名>       # 转换、核对、分块、冻结、预检
python -I -X utf8 "<ROOT>/_tools/vt.py" status --write
```
