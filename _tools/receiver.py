#!/usr/bin/env python3
"""接收端：把应用内浏览器里取到的页面 HTML 直接写到磁盘。

docs.vulkan.org 挡命令行下载，页面只能在应用内浏览器里取。取到的 HTML 不经过对话，
而是在页面里 POST 给这个程序，由它落盘。只监听 127.0.0.1；每个请求都要带上启动时
给的 token，POST 还要带预期的 Origin，免得本机其他网页往这里写东西。

    python -I -X utf8 receiver.py --root <项目根目录> --port 8766 --token <随机串> --origin https://docs.vulkan.org

接口：
    GET  /ping?token=…
    GET  /next?token=…&group=<组名>&count=<n>&offset=<n>
                           下一批还没抓取的页面地址（由 vt.py crawl-list 给出），浏览器按它逐页抓取
    POST /upload?token=…   {"id": 页面路径, "url": …, "title": …, "article": "<article>…</article>", …}
                           写入 <root>/_raw/<id>/article.html 和 meta.json；已存在时返回 exists，不覆盖
    POST /save?token=…     {"name": "nav.json", "content": "…"}
                           写入 <root>/_shared/<name>，只接受纯文件名
    GET  /media-next?token=…&count=<n>
                           下一批还没下载的图片地址（由 vt.py media-list 给出），浏览器按它逐个取回
    POST /media?token=…    {"url": 图片地址, "type": 内容类型, "data": base64} 或 {"url": …, "error": "说明"}
                           图片写入 <root>/_media/<地址哈希>/<文件名>（每张图片一个新目录），并登记到
                           _media/manifest.json。只收 docs.vulkan.org 上的图片，内容要和类型对得上
    POST /media-part?token=…  同上，再加 "seq" / "total"：超过单次上限的大图片分块传
"""
import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

ID_RE = re.compile(r'\A[A-Za-z0-9_][A-Za-z0-9_./-]*\Z')
NAME_RE = re.compile(r'\A[A-Za-z0-9_][A-Za-z0-9_.-]*\Z')
MAX_BODY = 32 * 1024 * 1024
META_KEYS = ('id', 'url', 'finalUrl', 'httpStatus', 'title', 'h1', 'textLength', 'textSha256', 'fetchedAt')
MEDIA_PREFIX = 'https://docs.vulkan.org/'
MEDIA_TYPES = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/gif': '.gif', 'image/svg+xml': '.svg', 'image/webp': '.webp'}
SVG_ACTIVE = re.compile(r'<script\b|\son[a-z]+\s*=|javascript:|<(?:xlink:)?href\s*=\s*["\'](?:https?:)?//', re.I)


def image_kind(data):
    """按文件头判断图片格式：png / jpg / gif / webp / svg；认不出来返回空串。"""
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    if data.startswith(b'\xff\xd8\xff'):
        return 'jpg'
    if data[:6] in (b'GIF87a', b'GIF89a'):
        return 'gif'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return 'webp'
    head = data[:512].lstrip(b'\xef\xbb\xbf \t\r\n')
    if head.startswith(b'<'):
        return 'svg'
    return ''


ATTACH_PREFIX = 'https://docs.vulkan.org/tutorial/latest/_attachments/'
ATTACH_MAX = 8 * 1024 * 1024
# 示例代码、着色器、构建脚本这些按扩展名认作文本；内容还必须确实是 UTF-8 文本
TEXT_EXT = {'.h', '.hpp', '.cpp', '.c', '.cc', '.slang', '.vert', '.frag', '.comp', '.glsl', '.hlsl', '.txt', '.cmake',
            '.py', '.json', '.xml', '.gradle', '.kts', '.md', '.bat', '.sh', '.obj', '.mtl', '.toml', '.yaml', '.yml'}


def attachment_kind(url, data):
    """附件的内容类型：pdf / png / text；扩展名不认识或内容和扩展名对不上的返回空串。"""
    if data.startswith(b'%PDF-'):
        return 'pdf' if url.lower().split('?')[0].endswith('.pdf') else ''
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png' if url.lower().split('?')[0].endswith('.png') else ''
    ext = os.path.splitext(urlparse(url).path)[1].lower()
    if ext in TEXT_EXT:
        try:
            text = data.decode('utf-8-sig')
        except UnicodeDecodeError:
            return ''
        return 'text' if text and '\x00' not in text else ''
    return ''


def write_atomic(path, data):
    """先写 .part 再改名，中途失败不会留下半截文件。"""
    tmp = path + '.part'
    with open(tmp, 'wb') as f:
        f.write(data)
    os.replace(tmp, path)


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        sys.stdout.write('%s %s\n' % (time.strftime('%H:%M:%S'), fmt % args))
        sys.stdout.flush()

    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Access-Control-Allow-Origin', self.server.origin)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def _token_ok(self):
        q = parse_qs(urlparse(self.path).query)
        return q.get('token', [''])[0] == self.server.token

    def do_OPTIONS(self):
        # 跨源预检；Access-Control-Allow-Private-Network 是给浏览器的本地网络限制用的
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', self.server.origin)
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.send_header('Access-Control-Max-Age', '600')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        if not self._token_ok():
            return self._send(403, {'status': 'error', 'error': 'bad token'})
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == '/ping':
            return self._send(200, {'status': 'ok', 'uploaded': self.server.count})
        count = int((q.get('count') or ['12'])[0])
        try:
            offset = int((q.get('offset') or ['0'])[0])
        except ValueError:
            offset = 0
        vt = os.path.join(self.server.root, '_tools', 'vt.py')
        if u.path == '/next':
            # 下一批要抓的地址：问 vt.py，免得地址清单经过对话传递
            group = (q.get('group') or [''])[0]
            p = subprocess.run([sys.executable, '-I', '-X', 'utf8', vt, 'crawl-list', group], capture_output=True)
            urls = json.loads(p.stdout.decode('utf-8', 'replace')) if p.returncode == 0 else []
            return self._send(200, {'status': 'ok', 'remaining': len(urls), 'urls': urls[offset:offset + count]})
        if u.path == '/media-next':
            # 下一批要取回的图片地址：同样问 vt.py
            p = subprocess.run([sys.executable, '-I', '-X', 'utf8', vt, 'media-list'], capture_output=True)
            urls = json.loads(p.stdout.decode('utf-8', 'replace')) if p.returncode == 0 else []
            return self._send(200, {'status': 'ok', 'remaining': len(urls), 'urls': urls[offset:offset + count]})
        if u.path == '/attachment-next':
            # 下一批要取回的附件（示例代码等）地址
            p = subprocess.run([sys.executable, '-I', '-X', 'utf8', vt, 'attachment-list'], capture_output=True)
            urls = json.loads(p.stdout.decode('utf-8', 'replace')) if p.returncode == 0 else []
            return self._send(200, {'status': 'ok', 'remaining': len(urls), 'urls': urls[offset:offset + count]})
        self._send(404, {'status': 'error', 'error': 'not found'})

    def do_POST(self):
        if not self._token_ok():
            return self._send(403, {'status': 'error', 'error': 'bad token'})
        if self.headers.get('Origin') != self.server.origin:
            return self._send(403, {'status': 'error', 'error': 'bad origin'})
        try:
            n = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            n = -1
        if n <= 0 or n > MAX_BODY:
            return self._send(413, {'status': 'error', 'error': 'bad size'})
        raw = self.rfile.read(n)
        try:
            data = json.loads(raw.decode('utf-8'))
        except Exception as e:
            return self._send(400, {'status': 'error', 'error': 'bad json: %s' % e})
        path = urlparse(self.path).path
        try:
            if path == '/upload':
                return self._send(200, self._save_page(data))
            if path == '/save':
                return self._send(200, self._save_named(data))
            if path == '/media':
                return self._send(200, self._save_media(data))
            if path == '/media-part':
                return self._send(200, self._save_media_part(data))
            if path == '/attachment':
                return self._send(200, self._save_attachment(data))
        except Exception as e:
            return self._send(500, {'status': 'error', 'error': '%s: %s' % (type(e).__name__, e)})
        self._send(404, {'status': 'error', 'error': 'not found'})

    def _save_page(self, d):
        pid = d.get('id') or ''
        parts = pid.split('/')
        if not ID_RE.match(pid) or '..' in parts or pid.startswith('_'):
            return {'status': 'error', 'error': 'bad id: %r' % pid}
        article = d.get('article')
        if not isinstance(article, str) or '<article' not in article:
            return {'status': 'error', 'error': 'no article in %s' % pid}
        folder = os.path.join(self.server.root, '_raw', *parts)
        target = os.path.join(folder, 'article.html')
        if os.path.exists(target):
            return {'status': 'exists', 'id': pid}
        os.makedirs(folder, exist_ok=True)
        title = str(d.get('title') or '').replace('<', '&lt;').replace('>', '&gt;')
        page = ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>%s</title>\n</head>\n<body>\n%s\n</body>\n</html>\n'
                % (title, article))
        write_atomic(target, page.encode('utf-8'))
        meta = {k: d[k] for k in META_KEYS if k in d}
        write_atomic(os.path.join(folder, 'meta.json'), json.dumps(meta, ensure_ascii=False, indent=1).encode('utf-8'))
        self.server.count += 1
        return {'status': 'ok', 'id': pid, 'chars': len(article)}

    def _save_named(self, d):
        name = d.get('name') or ''
        content = d.get('content')
        if not NAME_RE.match(name) or not isinstance(content, str):
            return {'status': 'error', 'error': 'bad name or content'}
        folder = os.path.join(self.server.root, '_shared')
        os.makedirs(folder, exist_ok=True)
        write_atomic(os.path.join(folder, name), content.encode('utf-8'))
        return {'status': 'ok', 'name': name, 'chars': len(content)}

    def _media_url_ok(self, url):
        return url.startswith(MEDIA_PREFIX) and ' ' not in url and '\\' not in url and len(url) < 2000

    def _record_media_error(self, url, error):
        manifest_path = os.path.join(self.server.root, '_media', 'manifest.json')
        os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
        with self.server.lock:
            manifest = {}
            if os.path.exists(manifest_path):
                with open(manifest_path, encoding='utf-8') as f:
                    manifest = json.load(f)
            manifest.setdefault('errors', {})[url] = str(error)[:300]
            write_atomic(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=1).encode('utf-8'))

    def _save_media(self, d):
        """一张图片（一次传完）：{"url", "type", "data"(base64)}；浏览器端没取到时传 {"url", "error"}，只记下原因。"""
        url = str(d.get('url') or '')
        if not self._media_url_ok(url):
            return {'status': 'error', 'url': url, 'error': 'not a docs.vulkan.org image url'}
        if d.get('error'):
            self._record_media_error(url, d['error'])
            return {'status': 'error', 'url': url, 'error': 'recorded: %s' % str(d['error'])[:120]}
        try:
            data = base64.b64decode(str(d.get('data') or ''), validate=True)
        except Exception as e:
            return {'status': 'error', 'url': url, 'error': 'bad base64: %s' % e}
        return self._store_image(url, str(d.get('type') or ''), data)

    def _save_media_part(self, d):
        """大图片分块传：{"url", "type", "seq", "total", "data"(base64)}。各块先存在 _media/.parts/<地址哈希>/ 下，
        收齐后拼接、校验、落盘。-> 最后一块返回落盘结果，之前的返回 {'status': 'part'}。"""
        url = str(d.get('url') or '')
        if not self._media_url_ok(url):
            return {'status': 'error', 'url': url, 'error': 'not a docs.vulkan.org image url'}
        try:
            seq, total = int(d.get('seq')), int(d.get('total'))
            data = base64.b64decode(str(d.get('data') or ''), validate=True)
        except Exception as e:
            return {'status': 'error', 'url': url, 'error': 'bad part: %s' % e}
        if not (0 <= seq < total <= 1000 and data):
            return {'status': 'error', 'url': url, 'error': 'bad part number or size'}
        folder = os.path.join(self.server.root, '_media', '.parts', hashlib.sha1(url.encode('utf-8')).hexdigest()[:16])
        os.makedirs(folder, exist_ok=True)
        write_atomic(os.path.join(folder, '%04d.part' % seq), data)
        parts = sorted(os.listdir(folder))
        if len(parts) != total:
            return {'status': 'part', 'url': url, 'got': len(parts), 'total': total}
        data = b''
        for name in parts:
            with open(os.path.join(folder, name), 'rb') as f:
                data += f.read()
            os.remove(os.path.join(folder, name))
        try:
            os.rmdir(folder)
            os.rmdir(os.path.dirname(folder))      # .parts 空了也一并去掉
        except OSError:
            pass
        return self._store_image(url, str(d.get('type') or ''), data)

    def _store_image(self, url, ctype, data):
        """校验内容并写进它自己的新目录 _media/<地址哈希>/，登记到 _media/manifest.json。"""
        manifest_path = os.path.join(self.server.root, '_media', 'manifest.json')
        os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
        with self.server.lock:
            manifest = {}
            if os.path.exists(manifest_path):
                with open(manifest_path, encoding='utf-8') as f:
                    manifest = json.load(f)
            ctype = ctype.split(';')[0].strip().lower()
            kind = image_kind(data)
            if not kind:
                return {'status': 'error', 'url': url, 'error': 'not an image (first bytes %r)' % data[:12]}
            if ctype not in MEDIA_TYPES:
                return {'status': 'error', 'url': url, 'error': 'unexpected content type %r' % ctype}
            if MEDIA_TYPES[ctype] != '.' + kind:
                return {'status': 'error', 'url': url, 'error': 'content is %s but type is %s' % (kind, ctype)}
            digest = hashlib.sha256(data).hexdigest()
            old = manifest.get(url)
            if isinstance(old, dict) and old.get('sha256') == digest and os.path.exists(os.path.join(self.server.root, *old['path'].split('/'))):
                return {'status': 'exists', 'url': url, 'bytes': len(data)}
            name = os.path.basename(urlparse(url).path) or ('image.' + kind)
            name = re.sub(r'[^\w.-]+', '_', name)
            stem = os.path.splitext(name)[0] or 'image'
            name = stem + '.' + kind
            folder = os.path.join(self.server.root, '_media', hashlib.sha1(url.encode('utf-8')).hexdigest()[:16])
            os.makedirs(folder, exist_ok=True)              # 这个目录只放这一张图片
            write_atomic(os.path.join(folder, name), data)
            manifest.setdefault('errors', {}).pop(url, None)
            manifest[url] = {'path': '_media/%s/%s' % (os.path.basename(folder), name), 'bytes': len(data), 'sha256': digest,
                             'type': ctype, 'savedAt': time.strftime('%Y-%m-%dT%H:%M:%S')}
            if kind == 'svg':
                active = SVG_ACTIVE.search(data.decode('utf-8', 'replace'))
                row = manifest.get('svg_active') if isinstance(manifest.get('svg_active'), list) else []
                manifest['svg_active'] = [u for u in row if u != url] + ([url] if active else [])
            write_atomic(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=1).encode('utf-8'))
            self.server.count += 1
            return {'status': 'ok', 'url': url, 'bytes': len(data), 'path': manifest[url]['path']}

    def _attachment_url_ok(self, url):
        return (url.startswith(ATTACH_PREFIX) and url != ATTACH_PREFIX and ' ' not in url and '\\' not in url
                and not url.endswith('/') and len(url) < 2000)

    def _save_attachment(self, d):
        """一个附件（示例代码等着色器源文件等，一次传完）：{"url", "data"(base64)}；浏览器端没取到时传 {"url", "error"}，只记下原因。
        只收文本、PDF、PNG，按内容和扩展名核对；写进它自己的新目录 _attachments/<地址哈希>/，登记到 _attachments/manifest.json。
        这些文件是下载来的不可信数据：只存放，不执行。"""
        url = str(d.get('url') or '')
        if not self._attachment_url_ok(url):
            return {'status': 'error', 'url': url, 'error': 'not an attachment url under ' + ATTACH_PREFIX}
        folder_root = os.path.join(self.server.root, '_attachments')
        manifest_path = os.path.join(folder_root, 'manifest.json')
        os.makedirs(folder_root, exist_ok=True)
        if d.get('error'):
            with self.server.lock:
                manifest = json.load(open(manifest_path, encoding='utf-8')) if os.path.exists(manifest_path) else {}
                manifest.setdefault('errors', {})[url] = str(d['error'])[:300]
                write_atomic(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=1).encode('utf-8'))
            return {'status': 'error', 'url': url, 'error': 'recorded: %s' % str(d['error'])[:120]}
        try:
            data = base64.b64decode(str(d.get('data') or ''), validate=True)
        except Exception as e:
            return {'status': 'error', 'url': url, 'error': 'bad base64: %s' % e}
        kind = attachment_kind(url, data)
        if not kind:
            return {'status': 'error', 'url': url, 'error': 'unsupported attachment (first bytes %r)' % data[:12]}
        if len(data) > ATTACH_MAX:
            return {'status': 'error', 'url': url, 'error': 'attachment too large: %d bytes' % len(data)}
        digest = hashlib.sha256(data).hexdigest()
        with self.server.lock:
            manifest = json.load(open(manifest_path, encoding='utf-8')) if os.path.exists(manifest_path) else {}
            old = manifest.get(url)
            if isinstance(old, dict) and old.get('sha256') == digest and os.path.exists(os.path.join(self.server.root, *old['path'].split('/'))):
                return {'status': 'exists', 'url': url, 'bytes': len(data)}
            name = unquote(os.path.basename(urlparse(url).path))      # 地址里的 %20 还原成空格，下一步再换成下划线
            name = re.sub(r'[^\w.-]+', '_', name) or 'attachment.bin'
            folder = os.path.join(folder_root, hashlib.sha1(url.encode('utf-8')).hexdigest()[:16])
            os.makedirs(folder, exist_ok=True)             # 这个目录只放这一个文件
            write_atomic(os.path.join(folder, name), data)
            manifest.setdefault('errors', {}).pop(url, None)
            manifest[url] = {'path': '_attachments/%s/%s' % (os.path.basename(folder), name), 'bytes': len(data), 'sha256': digest,
                             'type': kind, 'savedAt': time.strftime('%Y-%m-%dT%H:%M:%S')}
            write_atomic(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=1).encode('utf-8'))
            self.server.count += 1
            return {'status': 'ok', 'url': url, 'bytes': len(data), 'path': manifest[url]['path']}


def main():
    ap = argparse.ArgumentParser(description='本地接收端：接收浏览器上传的页面 HTML 并写盘')
    ap.add_argument('--root', required=True)
    ap.add_argument('--port', type=int, default=8766)
    ap.add_argument('--token', required=True)
    ap.add_argument('--origin', required=True)
    args = ap.parse_args()
    httpd = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    httpd.root = os.path.abspath(args.root)
    httpd.token = args.token
    httpd.origin = args.origin
    httpd.count = 0
    httpd.lock = threading.Lock()           # manifest.json 可能被并发的 /media 请求同时改写
    print('listening on http://127.0.0.1:%d, root=%s' % (args.port, httpd.root), flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
