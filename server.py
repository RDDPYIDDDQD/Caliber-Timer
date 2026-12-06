from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json, secrets, threading
key=secrets.token_urlsafe(24)
level=0
lock=threading.Lock()
page=Path(__file__).with_name('index.html').read_bytes()
class Handler(BaseHTTPRequestHandler):
 def reply(self,status,data,kind='application/json'):
  self.send_response(status); self.send_header('Content-Type',kind); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(data)
 def do_GET(self):
  if self.path=='/state':
   with lock: data=json.dumps({'level':level}).encode()
   self.reply(200,data)
  elif self.path.split('?')[0]=='/': self.reply(200,page,'text/html; charset=utf-8')
  else: self.reply(404,b'{}')
 def do_POST(self):
  global level
  if self.path!='/state' or self.headers.get('Authorization')!='Bearer '+key: return self.reply(403,b'{}')
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=100: raise ValueError()
   d=json.loads(self.rfile.read(n)); delta=d['delta']
   if type(delta) is not int or delta not in (-1,0,1): raise ValueError()
   with lock:
    level=0 if delta==0 else max(0,min(5,level+delta)); data=json.dumps({'level':level}).encode()
   self.reply(200,data)
  except (ValueError,KeyError,TypeError): self.reply(400,b'{}')
 def log_message(self,*args): pass
if __name__=='__main__':
 print('MASTER: http://localhost:8765/#'+key,flush=True)
 print('PLAYERS: http://YOUR-IP:8765/ (or your HTTPS tunnel URL)',flush=True)
 ThreadingHTTPServer(('0.0.0.0',8765),Handler).serve_forever()
