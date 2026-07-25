#!/usr/bin/env python3
"""
ChatGPT Archive server — serves files and handles conversation deletion.
Usage: python3 serve.py [port]
"""
import json, os, subprocess, sys, threading, urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

PORT  = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
ARCHIVE = Path(__file__).resolve().parent

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ARCHIVE), **kw)

    def log_message(self, *a):
        pass  # quiet

    def do_DELETE(self):
        name = urllib.parse.unquote(self.path.lstrip('/'))
        target = (ARCHIVE / name).resolve()
        # Reject path traversal by confirming the resolved file sits directly
        # in ARCHIVE. A plain '..' substring check is wrong here: many archived
        # conversations end their title with a period, yielding legitimate
        # filenames like "Persian Cuisine Overview..md" that contain '..'.
        safe = (name.endswith('.md')
                and not name.startswith('_')
                and os.sep not in name
                and target.parent == ARCHIVE.resolve())
        if safe:
            # Idempotent delete: a file that's already gone means the delete
            # already happened (e.g. a browser tab left open across a rebuild or
            # an earlier delete). Report success either way and make sure the
            # index no longer lists it, rather than 404-ing a stale row.
            existed = target.is_file()
            if existed:
                target.unlink()
            _drop_from_index(name)
            print(f"  {'deleted' if existed else 'already gone'}: {name}")
            self._reply(200, b'deleted' if existed else b'already gone')
        else:
            self._reply(403, b'forbidden')

    def _reply(self, code, body):
        self.send_response(code)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(body)


def _drop_from_index(deleted):
    idx = ARCHIVE / '_search_index.json'
    try:
        data = json.loads(idx.read_text(encoding='utf-8'))
        data = [c for c in data if c.get('file') != deleted]
        idx.write_text(
            json.dumps(data, ensure_ascii=False, separators=(',', ':')),
            encoding='utf-8'
        )
    except Exception as e:
        print(f"Index update failed: {e}")


if __name__ == '__main__':
    url = f'http://localhost:{PORT}/_INDEX.html'
    print(f'Serving  {ARCHIVE}')
    print(f'Open     {url}')
    print('Ctrl+C to stop\n')
    
    HTTPServer(('', PORT), Handler).serve_forever()
