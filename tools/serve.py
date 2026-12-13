"""Serve only the compiled website on loopback, never the project root."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from pathlib import Path

site=Path(__file__).resolve().parents[1]/'site'
if not (site/'index.html').is_file():raise SystemExit('Run npm run build first.')
server=ThreadingHTTPServer(('127.0.0.1',4173),partial(SimpleHTTPRequestHandler,directory=str(site)))
print('http://127.0.0.1:4173/',flush=True)
try:server.serve_forever()
except KeyboardInterrupt:pass
finally:server.server_close()
