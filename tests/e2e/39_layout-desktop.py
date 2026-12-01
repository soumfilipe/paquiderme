import os
import json
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
BASE="http://localhost:8765/"; IMG=BASE+"brand/logo-mark.svg"; H="https://organica.social"
CORS={"access-control-allow-origin":"*","access-control-allow-headers":"*","access-control-allow-methods":"*","access-control-expose-headers":"Link"}
def acc(i,u): return {"id":str(i),"username":u,"acct":u,"display_name":u.title(),"avatar":IMG,"avatar_static":IMG,"header":"","header_static":"","url":H+"/@"+u,"note":"","fields":[],"emojis":[],"followers_count":1,"following_count":1,"statuses_count":1,"created_at":"2025-03-10T00:00:00Z","locked":False,"bot":False}
me=acc(1,"filipe"); U=[acc(10+i,n) for i,n in enumerate(["ana","bob","carl","dani","edu","fabi","gil","hugo"])]
def st(i,t):
    return {"id":str(i),"created_at":"2026-11-19T20:00:00Z","visibility":"public","sensitive":False,"spoiler_text":"","content":f"<p>{t}</p>","url":"https://x/%d"%i,"uri":"https://x/%d"%i,"account":me,"media_attachments":[],"mentions":[],"emojis":[],"reblogs_count":0,"favourites_count":0,"replies_count":0,"reblogged":False,"favourited":False,"reblog":None,"poll":None}
S1=st(50,"MINHA PUBLICACAO UM"); S2=st(51,"MINHA PUBLICACAO DOIS")
def n(i,t,a,s=None): return {"id":str(i),"type":t,"created_at":"2026-11-19T22:%02d:00Z"%(59-i),"account":a,"status":s}
NOTIFS=[n(1,"favourite",U[0],S1),n(2,"reblog",U[1],S1),n(3,"reblog",U[2],S1),n(4,"favourite",U[3],S2),n(5,"reblog",U[4],S1),n(6,"follow",U[5]),n(7,"follow",U[6]),n(8,"follow",U[7]),n(9,"mention",U[0],st(60,"OI @filipe"))]
SEARCHED=[]; POSTS=[]
def handle(route,request):
    url=urlparse(request.url); path=url.path; q=parse_qs(url.query)
    if request.method=="OPTIONS": return route.fulfill(status=200,headers=CORS)
    def js(o,s=200): route.fulfill(status=s,headers={**CORS,"content-type":"application/json"},body=json.dumps(o))
    if path=="/api/v1/apps": return js({"client_id":"c","client_secret":"s"})
    if path=="/oauth/authorize": return route.fulfill(status=302,headers={"location":f"{q['redirect_uri'][0]}?code=abc&state={q['state'][0]}"})
    if path=="/oauth/token": return js({"access_token":"t","token_type":"Bearer"})
    if path=="/api/v1/accounts/verify_credentials": return js(me)
    if path=="/api/v1/timelines/home":
        IMG2=BASE+"icons/icon-512.png"
        com_midia={**st(30,"COM IMAGEM"),"media_attachments":[{"id":"m1","type":"image","url":IMG2,"preview_url":IMG2,"description":"x","meta":{"original":{"width":512,"height":512}}}]}
        com_card={**st(31,"COM CARTAO"),"card":{"url":"https://exemplo.org/a","title":"Titulo","description":"Descricao","image":IMG2,"provider_name":"Exemplo","type":"link","width":512,"height":512}}
        return js([com_midia,com_card])
    if path=="/api/v1/timelines/public": return js([st(12,"PUBLICA LOCAL")])
    if path=="/api/v1/notifications": return js(NOTIFS)
    if path in("/api/v1/lists",): return js([])
    if path=="/api/v1/markers" and request.method=="POST": POSTS.append(json.loads(request.post_data)); return js({})
    if path=="/api/v1/statuses/29": return js(st(29,"PAI"))
    if path=="/api/v1/statuses/29/context": return js({"ancestors":[],"descendants":[]})
    if path=="/api/v1/markers": return js({"home":{"last_read_id":"14","version":1,"updated_at":"2026-11-19T20:00:00Z"}})
    if path=="/api/v1/statuses/12/favourite": POSTS.append("fav12"); return js({**st(12,"x"),"favourited":True,"favourites_count":1})
    if path=="/api/v2/instance": return js({"configuration":{}})
    if path=="/api/v1/push/subscription": return js({"error":"x"},404)
    if path=="/api/v2/search": SEARCHED.append(q["q"][0]); return js({"accounts":[U[0]],"hashtags":[],"statuses":[st(70,"ACHADA lua")]})
    if path.endswith("/statuses"): return js([])
    return js({"error":"nm "+path},404)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None,args=["--no-sandbox"])
    ctx=b.new_context(bypass_csp=True,viewport={"width":390,"height":844},is_mobile=True,has_touch=True,service_workers="block",locale="pt-BR")
    page=ctx.new_page(); errs=[]
    page.on("pageerror",lambda e:errs.append(str(e)))
    page.on("console",lambda m: m.type=="error" and "WebSocket" not in m.text and "Failed to load" not in m.text and errs.append(m.text))
    page.route(H+"/**",handle)
    def medidas():
        return page.evaluate("""()=>{const r=s=>{const e=document.querySelector(s);const b=e.getBoundingClientRect();return {w:b.width,h:b.height,l:b.left,r:b.right}};
          return {view:r('#view'),tabs:r('#tabs'),fab:r('#fab'),img:r('.media img'),card:r('.card-img')}}""")
    def ir(w,h,mobile):
        page.set_viewport_size({"width":w,"height":h}); page.goto(BASE); page.wait_for_selector(".status .media img"); page.wait_for_function("[...document.images].every(i=>i.complete)"); page.wait_for_timeout(300)
    page.goto(BASE); page.click("#login-form button.ro-botao--principal"); page.wait_for_selector(".status")
    for w in (1280,1920,2560):
        ir(w,900,False); m=medidas()
        assert m["view"]["w"]<=642, (w,m["view"])
        assert abs((m["view"]["l"]+m["view"]["r"])/2-w/2)<20, m["view"]          # centralizada
        assert m["fab"]["r"]<=m["view"]["r"]+1, m
        if w>=1000:   # barra lateral, à esquerda da coluna, sem cobri-la
            assert m["tabs"]["r"]<=m["view"]["l"]+1 and m["tabs"]["w"]<=100, m["tabs"]
            ts=page.evaluate("[...document.querySelectorAll('#tabs button')].map(b=>b.getBoundingClientRect().top)")
            assert ts==sorted(ts) and ts[-1]-ts[0]>100, ts   # empilhados na vertical
            page.click('#tabs button[data-tab="explore"]'); page.wait_for_selector("#tabs [data-tab=explore][aria-current=page]")
            page.click('#tabs button[data-tab="home"]')
        else:
            assert m["tabs"]["w"]<=642, m["tabs"]
        assert abs(m["img"]["w"]-m["img"]["h"])<2, m["img"]                      # imagem quadrada continua quadrada
        assert m["img"]["w"]<=512.5, m["img"]                                     # sem ampliar além do tamanho natural
        assert m["card"]["h"]<=321, m["card"]
    page.screenshot(path="/tmp/desktop.png")
    ir(800,900,False); m=medidas(); assert m['tabs']['w']<=642 and m['tabs']['h']<100, m['tabs']   # 720–999: barra embaixo, na coluna
    ir(390,844,True); m=medidas()
    assert abs(m["view"]["w"]-390)<2 and abs(m["tabs"]["w"]-390)<2, m              # celular não muda
    assert not errs, errs
    print("ok"); b.close()
