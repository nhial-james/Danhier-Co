"""Robust local static server for testing (larger connection backlog than python -m http.server)."""
import functools, http.server, os, sys
class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 256
    daemon_threads = True
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import SITE as site
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8770
Server(('127.0.0.1', port), functools.partial(Quiet, directory=site)).serve_forever()
