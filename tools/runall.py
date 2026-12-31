import sys,json,time
from playwright.sync_api import sync_playwright
ms=json.load(open('models.json'))
AX="[-0.62,-0.5,-0.6]"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':900,'height':600});pg.on('pageerror',lambda e:print('ERR',str(e)[:200]))
    pg.route('**/*',lambda r:(r.continue_() if r.request.url.startswith('file:') else r.abort()))
    pg.goto('file:///home/claude/yv/viewer.html');pg.wait_for_timeout(2500);pg.add_script_tag(path='hl.js')
    out={}
    for m in ms:
        k=m[0];t=time.time()
        try:
            pg.evaluate("k=>{APP.build(k);try{APP.setDoors(0);APP.setSlide(0)}catch(e){}}",k);pg.wait_for_timeout(150)
            dm=pg.evaluate("(()=>{try{return APP.dims()}catch(e){return null}})()")
            a=pg.evaluate("HL("+AX+",[0,1,0],{maxTri:80000,step:5})")
            out[k]={'a':a,'dims':dm}
            print(k,len(a['segs']),len(a['ctx']),end=' | ',flush=True)
        except Exception as e: print(k,'FAIL',str(e)[:150],flush=True)
    # the viewer's own cat, dog and person, for scale
    an=pg.evaluate("""(()=>{const G=APP._G(),S=G.parent,r=[];S.children.forEach((c,i)=>{if(c===G||!c.isObject3D||c.isLight||c.isCamera)return;let n=0;c.traverse(o=>{if(o.isMesh)n++});if(!n)return;const v=c.visible;c.visible=true;c.updateMatrixWorld(true);const s=HL([-0.62,-0.5,-0.6],[0,1,0],{maxTri:80000,step:3},c);c.visible=v;r.push({i:i,n:n,a:s})});return r})()""")
    print('scene objects',[(x['i'],x['n'],x['a'] and x['a']['box']) for x in an])
    json.dump(out,open('all.json','w'));json.dump(an,open('animals.json','w'));b.close()
