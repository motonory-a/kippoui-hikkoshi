#!/usr/bin/env python3
"""@kaiun_hikkoshi のリール（2026-11-29 作成。japan-power-spots の ig/reels/hook.py と同じ考え方）
- 1080x1920・約8.5秒・最初の1コマに大きな問いかけ・2秒ごとに切り替え・無音トラック付き
- ナビ子の絵は横幅いっぱいで下に置き、上の帯（ぼかした同じ絵）に文字を出す → 顔と体に文字を重ねない
- 静止画は、ゆっくりズーム（mode='in'）か横移動（mode='pan'）で動かす
使い方: from reel import make; make(out_mp4, shots)
  shots = [{'src': 'ig/tool/base/guide-smile.png', 'dur': 2.5, 'big': '大きい文字', 'small': '小さい文字',
            'mode': 'in' | 'pan' | 'out', 'fy': ズームの中心(縦0〜1, 既定0.55)}]
"""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1080, 1920
TOP = 560          # 絵の上端（ここより上が文字の帯）
SERIF = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
NAVY = (18, 33, 62); GOLD = (255, 214, 140)
HANDLE = '@kaiun_hikkoshi'


def _font(p, s):
    return ImageFont.truetype(p, s, index=0)


def _lines(d, text, path, size, maxw):
    """\\n で明示的に改行。各行が入らなければ文字を小さくする。返り値 [(行, font)]"""
    out = []
    for ln in text.split('\n'):
        s = size; f = _font(path, s)
        while d.textlength(ln, font=f) > maxw and s > 40:
            s -= 2; f = _font(path, s)
        out.append((ln, f))
    return out


def overlay(big, small, first):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lines_b = _lines(d, big, SERIF, 108 if first else 88, W - 100) if big else []
    lines_s = _lines(d, small, SANS, 54, W - 120) if small else []
    hb = sum(int(f.size * 1.25) for _, f in lines_b)
    hs = (18 + sum(int(f.size * 1.35) for _, f in lines_s)) if lines_s else 0
    y = max(150, (TOP - 60 - hb - hs) // 2 + 70)   # 帯の中で上下中央（上の150pxはInstagramの表示に隠れるので避ける）
    for ln, f in lines_b:
        d.text((W // 2, y), ln, font=f, fill=(255, 255, 255), anchor='mt', stroke_width=7, stroke_fill=NAVY)
        y += int(f.size * 1.25)
    if lines_s:
        y += 18
        for ln, f in lines_s:
            d.text((W // 2, y), ln, font=f, fill=GOLD, anchor='mt', stroke_width=5, stroke_fill=NAVY)
            y += int(f.size * 1.35)
    if y > TOP - 10:
        raise ValueError(f'文字が帯からはみ出し: {big!r} {small!r} y={y}')
    d.text((W - 40, TOP - 46), HANDLE, font=_font(SANS, 30), fill=(255, 255, 255, 230), anchor='rt', stroke_width=3, stroke_fill=NAVY)
    return im


def frame(src):
    """ぼかした背景 + 横幅いっぱいの絵（上端 TOP）"""
    im = Image.open(src).convert('RGB')
    fg = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    s = max(W / im.width, H / im.height)
    bg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    bx, by = (bg.width - W) // 2, 0
    bg = bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    out = bg.copy()
    fh = min(fg.height, H - TOP)
    out.paste(fg.crop((0, 0, W, fh)), (0, TOP))
    # 絵の上端を帯になじませる
    g = Image.new('L', (1, 40)); [g.putpixel((0, i), int(255 * i / 39)) for i in range(40)]
    mask = g.resize((W, 40)); strip = bg.crop((0, TOP, W, TOP + 40))
    out.paste(strip, (0, TOP), Image.eval(mask, lambda v: 255 - v))
    return out


def make(out, shots, fps=30):
    tmp = tempfile.mkdtemp(); parts = []
    for i, sh in enumerate(shots):
        fr = os.path.join(tmp, f'f{i}.png'); frame(sh['src']).save(fr)
        ov = os.path.join(tmp, f'o{i}.png'); overlay(sh.get('big', ''), sh.get('small', ''), i == 0).save(ov)
        n = int(sh['dur'] * fps); mode = sh.get('mode', 'in'); fy = sh.get('fy', 0.55)
        if mode == 'in':
            z = f"1+0.07*on/{n}"; x = "iw/2-(iw/zoom/2)"
        elif mode == 'out':
            z = f"1.07-0.07*on/{n}"; x = "iw/2-(iw/zoom/2)"
        else:  # pan：少し寄った状態で左から右へ
            z = "1.08"; x = f"(iw-iw/zoom)*(0.15+0.7*on/{n})"
        y = f"(ih-ih/zoom)*{fy}"
        vf = (f"[0:v]scale={W*2}:{H*2},zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={fps},setsar=1[v];"
              f"[v][1:v]overlay=0:0,format=yuv420p")
        part = os.path.join(tmp, f'p{i}.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', fr, '-i', ov, '-filter_complex', vf,
                        '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', part], check=True)
        parts.append(part)
    lst = os.path.join(tmp, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    total = sum(s['dur'] for s in shots)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-f', 'lavfi', '-t', str(total), '-i', 'anullsrc=r=44100:cl=stereo',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-shortest', '-movflags', '+faststart', out], check=True)
    return out
