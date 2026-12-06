# 取图片的脚本（在应用内浏览器里逐张取回，交给本地接收程序）

成品页面里的图片改成指向本地文件 `_media/<地址哈希>/<文件名>`（`vt.py` 的 `localize_media`，在 `finish` 和 `prepare` 里自动做）。
图片本身同样只能在应用内浏览器里取：docs.vulkan.org 的命令行下载会被 Cloudflare 挡住。页面里的 `fetch()` 取图片是通的
（取网页 HTML 不通，所以网页是用标签页导航抓的）。

## 1. 启动接收程序（后台运行）

```bash
python -I -X utf8 "<ROOT>/_tools/receiver.py" --root "<ROOT>" --port 8766 --token <任意随机串> --origin https://docs.vulkan.org
```

`python -I -X utf8 "<ROOT>/_tools/vt.py" media-status` 看还差哪些；`media-list` 列出还没下载的图片地址。

## 2. 在浏览器工具里运行下面的脚本

前提：应用内浏览器里已经打开一个 `https://docs.vulkan.org/tutorial/latest/…` 的标签页（先手动通过 Cloudflare 验证）。
脚本在页面里启动一个后台任务（逐张 fetch 图片、base64 之后 POST 给接收程序），每次调用最多等 95 秒，任务没跑完就再运行一次。

```js
const browserPluginRoot =
  process.env.ZCODE_PLUGIN_ROOT ?? process.env.CLAUDE_PLUGIN_ROOT;
if (!browserPluginRoot) throw new Error("Browser plugin root is unavailable in the node_repl host");
const { join } = await import("node:path");
const { pathToFileURL } = await import("node:url");
const { setupBrowserRuntime } = await import(pathToFileURL(join(browserPluginRoot, "scripts", "browser-client.mjs")).href);
await setupBrowserRuntime({ globals: globalThis });

const TOKEN = "<token>", BASE = "http://127.0.0.1:8766";
const browser = await agent.browsers.getForUrl("https://docs.vulkan.org/tutorial/latest/00_Introduction.html");
const tabs = await browser.tabs.list();
const info = tabs.find((t) => (t.url || "").startsWith("https://docs.vulkan.org/tutorial/"));
if (!info) throw new Error("no docs.vulkan.org tutorial tab is open");
const tab = await browser.tabs.get(info.id);
const start = await tab.playwright.evaluate(async (a) => {
  const j0 = window.__vtMedia;
  if (j0 && !j0.done) return { resumed: true, total: j0.urls.length, n: j0.results.length };
  const batch = await (await fetch(a.base + "/media-next?token=" + a.token + "&count=200")).json();
  const job = window.__vtMedia = { urls: batch.urls, remainingBefore: batch.remaining, results: [], done: false, startedAt: Date.now() };
  const report = (url, error) =>
    fetch(a.base + "/media?token=" + a.token, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url, error }) }).then(() => {}, () => {});
  (async () => {
    for (const url of job.urls) {
      try {
        const r = await fetch(url);
        const type = (r.headers.get("content-type") || "").split(";")[0].trim().toLowerCase();
        if (!r.ok) {
          job.results.push({ url, status: "HTTP " + r.status });
          await report(url, "fetch returned HTTP " + r.status);
        } else if (!type.startsWith("image/")) {
          job.results.push({ url, status: "not an image: " + type });
          await report(url, "not an image: " + type);
        } else if (Number(r.headers.get("content-length") || 0) > 20 * 1024 * 1024) {
          job.results.push({ url, status: "too big for one upload: " + r.headers.get("content-length") + " bytes" });
          await report(url, "file is larger than 20 MB, use the tab-navigation method (see below)");
        } else {
          const bytes = new Uint8Array(await r.arrayBuffer());
          let bin = "";
          for (let i = 0; i < bytes.length; i += 32768) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 32768));
          const up = await (await fetch(a.base + "/media?token=" + a.token, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url, type, data: btoa(bin) }) })).json();
          job.results.push({ url, status: up.status + (up.error ? " " + up.error : ""), kb: Math.round(bytes.length / 1024) });
        }
      } catch (e) {
        const msg = "error " + String(e).slice(0, 140);
        job.results.push({ url, status: msg });
        await report(url, msg);
      }
      await new Promise((resolve) => setTimeout(resolve, 300));
    }
    job.done = true;
  })();
  return { started: true, remainingBefore: batch.remaining, total: batch.urls.length };
}, { token: TOKEN, base: BASE });

const deadline = Date.now() + 95000;
let state = null;
while (Date.now() < deadline) {
  await tab.playwright.waitForTimeout(2000);
  state = await tab.playwright.evaluate(() => {
    const j = window.__vtMedia;
    return j ? { done: j.done, total: j.urls.length, n: j.results.length, seconds: Math.round((Date.now() - j.startedAt) / 1000), results: j.results } : null;
  });
  if (!state || state.done) break;
}
const tally = {};
let kb = 0;
const problems = [];
for (const r of (state ? state.results : [])) {
  const key = String(r.status).split(" ")[0];
  tally[key] = (tally[key] || 0) + 1;
  kb += r.kb || 0;
  if (r.status !== "ok" && r.status !== "exists") problems.push(r.url.split("/").pop() + " | " + r.status);
}
nodeRepl.write(JSON.stringify({ start, done: state && state.done, n: state && state.n, total: state && state.total, seconds: state && state.seconds, tally, mb: Math.round(kb / 1024), problems }));
```

每张图片落在 `_media/<地址哈希>/<文件名>`（一张图片一个目录），登记在 `_media/manifest.json`（原地址、字节数、SHA-256）。
接收程序只收 docs.vulkan.org 上的图片，并按文件头核对内容。

## 3. 大文件（超过 20 MB）另行处理

Cloudflare 会对大文件单独弹验证页（全站只有两张 30 MB 左右的 GIF 动图是这样），页面里的 fetch 和 `<img>` 都是 403。
办法是用标签页直接打开图片地址（真实导航能通过验证，文件进浏览器缓存），回到任意一个 docs.vulkan.org 的网页后从缓存里分块读出来：

```js
// 1) await tab.goto(图片地址)，等 document.contentType 变成 image/*、document.readyState 变成 complete（大文件要等一会儿）
// 2) await tab.goto("https://docs.vulkan.org/tutorial/latest/00_Introduction.html")
// 3) 在页面里后台分块上传（每块 4 MB），这里只轮询进度
await tab.playwright.evaluate((a) => {
  const job = window.__vtBig = { done: false, log: [], t0: Date.now() };
  (async () => {
    try {
      const r = await fetch(a.url, { cache: "force-cache" });
      if (!r.ok) throw new Error("fetch " + r.status);
      const type = (r.headers.get("content-type") || "").split(";")[0].trim().toLowerCase();
      const bytes = new Uint8Array(await r.arrayBuffer());
      const CH = 4 * 1024 * 1024, total = Math.ceil(bytes.length / CH);
      let last = null;
      for (let seq = 0; seq < total; seq++) {
        let bin = "";
        for (let i = seq * CH; i < Math.min(bytes.length, (seq + 1) * CH); i += 32768) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 32768));
        last = await (await fetch(a.base + "/media-part?token=" + a.token, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url: a.url, type, seq, total, data: btoa(bin) }) })).json();
        job.log.push(seq + ":" + last.status);
        if (last.status === "error") break;
      }
      job.result = { bytes: bytes.length, parts: total, last };
    } catch (e) {
      job.result = { error: String(e).slice(0, 200) };
    }
    job.done = true;
  })();
  return true;
}, { url: 图片地址, token: TOKEN, base: BASE });
// 之后轮询 window.__vtBig，直到 done；最后一块返回 status: "ok"。
```

## 4. 取完

```bash
python -I -X utf8 "<ROOT>/_tools/vt.py" media-status          # 应当是全部 downloaded、全部页面 fully local
python -I -X utf8 "<ROOT>/_tools/vt.py" finish <页面id>        # 页面要重新 finish 才会改用本地图片
python -I -X utf8 "<ROOT>/_tools/vt.py" status --write
```

之后翻译新页面时 `finish` 会自动改写图片地址，不用再手动处理。

## 视频

站点正文里没有嵌入的视频（没有 `<video>`、`<iframe>`）。只有基础教程里 3 个指向 YouTube 的外链
（3Blue1Brown 的线性代数系列），那是第三方内容，不在本站许可证范围内，也没有下载，页面上保留为链接。

## 5. 附件（示例代码、着色器源文件的下载链接）

页面里指向 `_attachments/…` 的链接（`.cpp`、`.h`、`.slang`、`.vert`、`.frag`、构建脚本，另有 2 个 PDF、1 个 PNG、1 个 OBJ）
同样取回本地：`vt.py` 的 `localize_attachments` 在 `finish` / `prepare` / `refresh` 里把成品页面的链接改成
`_attachments/<地址哈希>/<文件名>`（每个文件一个目录，登记在 `_attachments/manifest.json`）。取回的文件是下载来的不可信数据，只存放、不执行。

做法和图片一样，只是换两个地址：接收程序的 `/attachment-next` 给地址、`/attachment` 收文件（`{"url", "data"}`，不用传 type，
接收程序按内容和扩展名核对：只收 UTF-8 文本、PDF、PNG）。把上面脚本里的 `/media-next`、`/media` 换成这两个即可，base64 上传前不用判断类型，
但内容类型是 `text/html` 时说明拿到的是验证页，要当作失败上报。

**先刷新页面再跑脚本**：Cloudflare 的放行有时效，过了之后页面里的 `fetch()` 一律拿到 403 的验证页（图片也是）。
在 `https://docs.vulkan.org/tutorial/latest/…` 的标签页里 `tab.reload()` 一次，等标题不再是“请稍候…”再开始。

`python -I -X utf8 "<ROOT>/_tools/vt.py" attachment-status` 看进度。原网站上有 11 个链接本身是坏的
（`_attachments/simple_engine/20_loading_models.cpp` 等 11 个 `.cpp` 返回 404），取不回来，页面上保留为原链接；
`_attachments/ml_inference/` 是目录页，不取。
