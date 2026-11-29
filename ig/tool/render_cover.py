#!/usr/bin/env python3
"""1枚目用：ナビ子の絵を大きく、上の帯に大きな問いかけ1行だけ（顔と体に文字を重ねない）1080x1350
使い方: python3 ig/tool/render_cover.py cover.json ig/wN
cover.json: {"covers":[{"id":"d2a","src":"ig/tool/base/guide-key.png","q":"引越しの日、<em>どう決める？</em>","shift":0}]}
  q   : 問いかけ1行（<em>はオレンジ）。入らなければ自動で文字を小さくする（60px未満は NG）
  shift: 絵を上にずらすpx（頭が切れない範囲で。既定0＝絵の上端を帯の下に合わせる）
"""
import base64, json, os, sys
from playwright.sync_api import sync_playwright
from PIL import Image

BAND = 230
CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:#fbf6ee}}
.p{{position:relative;width:1080px;height:1350px;font-family:"Noto Sans CJK JP",sans-serif}}
.band{{position:absolute;left:0;top:0;width:1080px;height:{BAND}px;background:linear-gradient(165deg,#fffaf0 0%,#fdf0dc 100%);z-index:2;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.band:after{{content:"";position:absolute;left:0;right:0;bottom:-28px;height:28px;background:linear-gradient(#fdf0dc,rgba(253,240,220,0))}}
.q{{font-family:"Noto Serif CJK JP",serif;font-weight:900;color:#17375e;white-space:nowrap;letter-spacing:.02em;line-height:1.2}}
.q em{{font-style:normal;color:#e8742a}}
.h{{font-size:24px;font-weight:800;color:#b07a45;letter-spacing:.08em;margin-top:14px}}
.img{{position:absolute;left:0;width:1080px;object-fit:cover;object-position:top}}
"""

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    bad = []
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': 1080, 'height': 1350})
        for c in spec['covers']:
            im = Image.open(c['src']); h = round(im.height * 1080 / im.width)
            b64 = base64.b64encode(open(c['src'], 'rb').read()).decode()
            top = BAND - c.get('shift', 0)
            html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="p">'
                    f'<img class="img" style="top:{top}px;height:{h}px" src="data:image/png;base64,{b64}">'
                    f'<div class="band"><div class="q" style="font-size:84px">{c["q"]}</div><div class="h">@kaiun_hikkoshi</div></div></div></body></html>')
            pg.set_content(html); pg.wait_for_timeout(250)
            size = pg.evaluate("""()=>{const q=document.querySelector('.q');let s=84;
              while(q.scrollWidth>1000&&s>40){s-=2;q.style.fontSize=s+'px'}return s}""")
            if size < 60: bad.append((c['id'], size))
            print(c['id'], 'font', size)
            png = os.path.join(out, c['id'] + '.png'); pg.screenshot(path=png)
            Image.open(png).convert('RGB').save(os.path.join(out, c['id'] + '.jpg'), quality=92, optimize=True, progressive=True)
            os.remove(png)
        br.close()
    print('NG(文字が小さすぎ):', bad if bad else 'なし')
