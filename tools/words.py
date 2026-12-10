"""words.py ROOT: words in the visible layer (what shows with every fold closed) and in total, per part.
v9 target: about 2,500 visible words. Run from the folder that holds index.html, or pass its path."""
import asyncio, sys, json, http.server, socketserver, threading, functools
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
JS = r'''()=>{
  const n=t=>(t.match(/[A-Za-z0-9’'%§&–-]+/g)||[]).filter(w=>/[A-Za-z0-9]/.test(w)).length;
  function vis(el){
    let t='';
    for(const c of el.childNodes){
      if(c.nodeType===3){t+=' '+c.textContent;continue;}
      if(c.nodeType!==1)continue;
      if(c.hidden||c.hasAttribute('hidden')||c.getAttribute('aria-hidden')==='true')continue;
      const s=getComputedStyle(c);if(s.display==='none'||s.visibility==='hidden'||c.classList.contains('sr-only'))continue;
      if(c.matches('script,style,svg,.game'))continue;
      t+=' '+vis(c);
    }
    return t;
  }
  const out={};let V=0,T=0;
  const parts=[['hero',document.querySelector('.hero')]].concat([...document.querySelectorAll('section.case')].map(s=>[s.id,s]));
  parts.push(['author+footer',document.querySelector('#author')]);
  for(const [id,el] of parts){if(!el)continue;const v=n(vis(el)),t=n(el.textContent);out[id]={visible:v,total:t};V+=v;T+=t;}
  out.ALL={visible:V,total:T};return out;}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        await pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle'); await pg.wait_for_timeout(400)
        print(json.dumps(await pg.evaluate(JS), indent=1)); await b.close()
asyncio.run(main())
