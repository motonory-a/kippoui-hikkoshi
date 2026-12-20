# 2026-12-20 第6週（12/21〜12/27）— 2026-12-15 改革の初週
# 週3本：リール1（冬至）・カルーセル2（本命星別の連載 一白水星・二黒土星）
# 表紙の絵は ChatGPT(dot) 作（ig/w6/src/、IGK-01）。中の方位図・時期・生まれ年のページは正確さのためこのスクリプトで作る。
# 吉方位と時期は index.html の計算（yearBoard / monthGrade）で確かめた結果だけ。2027年の方位は 2027-02-04（立春）から。
# 使い方: cd kippoui-hikkoshi && python3 ig/w6/build.py
import math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
OUT = 'ig/w6'; SRC = 'ig/w6/src/'
SERIF = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
SANSR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
W, H = 1080, 1350
SAFE = (80, 135, 1000, 1215)       # 左・上・右・下（この内側に文字）
TOPRIGHT = (860, 0, 1080, 240)     # 「1/2」表示のため空ける
HANDLE = '@kaiun_hikkoshi'


def F(p, s):
    return ImageFont.truetype(p, s, index=0)   # index 0 = JP


BOXES = []   # 文字の外枠（安全範囲の点検用）


def text(d, xy, s, font, fill, anchor='mm', stroke=0, sfill=None):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)
    BOXES.append(d.textbbox(xy, s, font=font, anchor=anchor, stroke_width=stroke))


def check(name, w=W, h=H, safe=SAFE, avoid=(TOPRIGHT,)):
    bad = []
    for b in BOXES:
        if b[0] < safe[0] or b[1] < safe[1] or b[2] > safe[2] or b[3] > safe[3]:
            bad.append(('はみ出し', b))
        for a in avoid:
            if b[0] < a[2] and b[2] > a[0] and b[1] < a[3] and b[3] > a[1]:
                bad.append(('右上/ボタンに重なる', b))
    BOXES.clear()
    if bad:
        raise SystemExit(f'NG(はみ出し) {name}: {bad}')
    print('OK', name)


def bg(art, veil, alpha):
    im = Image.open(SRC + art).convert('RGB').resize((W, H))
    v = Image.new('RGB', (W, H), veil)
    return Image.blend(im, v, alpha)


# ---------------- 星ごとの中身（index.html の計算結果） ----------------
STARS = {
    'ippaku': {
        'name': '一白水星', 'art': '01_ippaku_art.png', 'cover': '01_ippaku_cover.png',
        'veil': (236, 242, 250), 'ink': (24, 40, 84), 'accent': (214, 150, 40), 'good_fill': (255, 222, 140),
        'dirs': {'N': ('×', '五黄殺'), 'NE': ('×', '歳破'), 'E': ('◎', '七赤'), 'SE': ('×', '本命的殺'),
                 'S': ('×', '暗剣殺'), 'SW': ('◎', '六白'), 'W': ('×', '相性×'), 'NW': ('×', '本命殺')},
        'good': '東 と 南西',
        'months': [('東', ['2/4〜3/5', '7/7〜8/7', '10/8〜12/6']),
                   ('南西', ['6/6〜8/7', '10/8〜11/7'])],
        'years': ['1954', '1963', '1972', '1981', '1990', '1999', '2008', '2017'],
    },
    'jikoku': {
        'name': '二黒土星', 'art': '02_jikoku_art.png', 'cover': '02_jikoku_cover.png',
        'veil': (250, 242, 228), 'ink': (78, 46, 20), 'accent': (196, 96, 30), 'good_fill': (255, 210, 150),
        'dirs': {'N': ('×', '五黄殺'), 'NE': ('×', '歳破'), 'E': ('×', '本命的殺'), 'SE': ('◎', '八白'),
                 'S': ('×', '暗剣殺'), 'SW': ('◎', '六白'), 'W': ('×', '本命殺'), 'NW': ('×', '相性×')},
        'good': '南東 と 南西',
        'months': [('南東', ['7/7〜10/7']),
                   ('南西', ['4/5〜5/5', '6/6〜8/7'])],
        'years': ['1953', '1962', '1971', '1980', '1989', '1998', '2007', '2016'],
    },
}
PJ = {'N': '北', 'NE': '北東', 'E': '東', 'SE': '南東', 'S': '南', 'SW': '南西', 'W': '西', 'NW': '北西'}
ANG = {'N': 0, 'NE': 45, 'E': 90, 'SE': 135, 'S': 180, 'SW': 225, 'W': 270, 'NW': 315}


def header(d, st, label):
    # 上の小見出し（左寄せ。右上は空ける）
    text(d, (100, 190), f'{st["name"]}の人の2027年', F(SANS, 40), st['ink'], 'lm')
    text(d, (100, 250), label, F(SANSR, 30), st['ink'], 'lm')


def footer(d, st, n):
    text(d, (540, 1180), f'{HANDLE}　{n}/4', F(SANSR, 26), st['ink'], 'mm')


def slide_compass(key):
    st = STARS[key]; im = bg(st['art'], st['veil'], 0.72); d = ImageDraw.Draw(im, 'RGBA')
    header(d, st, '2027年2月4日（立春）からの1年間')
    cx, cy, R, r0 = 540, 640, 300, 92
    for p, a in ANG.items():
        mark, why = st['dirs'][p]
        a1, a2 = a - 22.5, a + 22.5
        pts = [(cx + r0 * math.sin(math.radians(t)), cy - r0 * math.cos(math.radians(t))) for t in [a1 + i * 45 / 20 for i in range(21)]]
        pts += [(cx + R * math.sin(math.radians(t)), cy - R * math.cos(math.radians(t))) for t in [a2 - i * 45 / 20 for i in range(21)]]
        fill = st['good_fill'] + (255,) if mark == '◎' else (255, 255, 255, 150)
        d.polygon(pts, fill=fill, outline=(255, 255, 255, 255))
        d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=4)
        lx = cx + 205 * math.sin(math.radians(a)); ly = cy - 205 * math.cos(math.radians(a))
        if mark == '◎':
            text(d, (lx, ly - 22), PJ[p], F(SERIF, 64), st['ink'])
            text(d, (lx, ly + 36), 'いい方角', F(SANS, 28), st['accent'])
        else:
            col = (110, 110, 120)
            text(d, (lx, ly - (16 if why else 0)), PJ[p], F(SERIF, 40), col)
            if why:
                text(d, (lx, ly + 26), why, F(SANSR, 24), col)
    d.ellipse((cx - r0 + 6, cy - r0 + 6, cx + r0 - 6, cy + r0 - 6), fill=st['ink'] + (235,))
    text(d, (cx, cy - 14), '上が北', F(SANS, 26), (255, 255, 255))
    text(d, (cx, cy + 20), '（地図と同じ）', F(SANSR, 18), (255, 255, 255))
    text(d, (540, 1015), st['good'], F(SERIF, 96), st['accent'], stroke=6, sfill=(255, 255, 255))
    text(d, (540, 1100), '灰色は、引越しを避けたいとされる方角', F(SANSR, 28), st['ink'])
    footer(d, st, 2)
    check(f'{key} compass'); return im


def slide_months(key):
    st = STARS[key]; im = bg(st['art'], st['veil'], 0.8); d = ImageDraw.Draw(im, 'RGBA')
    header(d, st, '引越しの時期の目安')
    y = 330
    for name, ranges in st['months']:
        rows = (len(ranges) + 1) // 2
        h = 120 + 92 * rows
        d.rounded_rectangle((100, y, 980, y + h), 28, fill=(255, 255, 255, 215), outline=st['accent'] + (255,), width=4)
        text(d, (150, y + 62), name, F(SERIF, 62), st['accent'], 'lm')
        text(d, (150 + 66 * len(name) + 20, y + 66), 'へ動くなら', F(SANSR, 30), st['ink'], 'lm')
        for i, r in enumerate(ranges):
            px = 140 + (i % 2) * 420; py = y + 120 + 92 * (i // 2)
            d.rounded_rectangle((px, py, px + 400, py + 76), 38, fill=st['good_fill'] + (255,))
            text(d, (px + 200, py + 38), r, F(SANS, 46), st['ink'])
        y += h + 30
    # 損失回避：1月はまだ今年の方位
    d.rounded_rectangle((100, y, 980, y + 150), 24, fill=st['ink'] + (235,))
    text(d, (540, y + 50), '2027年1月の引越しは要注意', F(SANS, 40), (255, 230, 150))
    text(d, (540, y + 108), '2月3日までは、まだ2026年の方位です', F(SANSR, 32), (255, 255, 255))
    text(d, (540, y + 200), '本命星で見た目安です。くわしい日はサイトで', F(SANSR, 28), st['ink'])
    footer(d, st, 3)
    check(f'{key} months'); return im


def slide_years(key):
    st = STARS[key]; im = bg(st['art'], st['veil'], 0.76); d = ImageDraw.Draw(im, 'RGBA')
    text(d, (540, 250), 'あなたは', F(SANS, 44), st['ink'])
    text(d, (540, 345), f'{st["name"]}？', F(SERIF, 100), st['accent'], stroke=6, sfill=(255, 255, 255))
    d.rounded_rectangle((100, 440, 980, 790), 28, fill=(255, 255, 255, 215))
    ys = st['years']
    for i, y in enumerate(ys):
        cx = 215 + (i % 4) * 217; cy = 525 + (i // 4) * 100
        text(d, (cx, cy), y, F(SANS, 56), st['ink'])
    text(d, (540, 740), '年生まれの人', F(SANSR, 32), st['ink'])
    text(d, (540, 850), '1月1日〜立春の前日に生まれた人は', F(SANSR, 32), st['ink'])
    text(d, (540, 900), '前の年の星になります', F(SANSR, 32), st['ink'])
    d.rounded_rectangle((100, 960, 980, 1120), 28, fill=st['ink'] + (240,))
    text(d, (540, 1010), 'あなたの星は？', F(SANS, 44), (255, 230, 150))
    text(d, (540, 1072), 'プロフィールのリンクから無料で調べられます', F(SANSR, 32), (255, 255, 255))
    footer(d, st, 4)
    check(f'{key} years'); return im


def save(im, name):
    p = f'{OUT}/{name}.jpg'; im.convert('RGB').save(p, quality=92); return p


def grid_preview(paths, out):
    """プロフィール一覧の見え方（3:4 に中央で切る）を並べて確かめる"""
    th = []
    for p in paths:
        im = Image.open(p).convert('RGB')
        w, h = im.size; tw = w; tht = round(w * 4 / 3)
        if tht > h: tht = h; tw = round(h * 3 / 4)
        x0 = (w - tw) // 2; y0 = (h - tht) // 2
        th.append(im.crop((x0, y0, x0 + tw, y0 + tht)).resize((360, 480)))
    g = Image.new('RGB', (360 * len(th) + 4 * (len(th) - 1), 480), 'white')
    for i, t in enumerate(th):
        g.paste(t, (i * 364, 0))
    g.save(out)


# ---------------- リール（冬至） ----------------
RW, RH = 1080, 1920
RSAFE = (60, 240, 1020, 1680)          # 中央 1080×1440 の範囲・上下240pxを避ける
RAVOID = ((880, 1250, 1080, 1920),)    # 右下のボタン


def reel_frame(art):
    """1080×1350 の絵を縦長に：上下は絵の端の色をのばしてつなぐ（0秒目から明るい・ゴーストなし）"""
    im = Image.open(SRC + art).convert('RGB')
    ext = (RH - im.height) // 2
    top = im.crop((0, 0, RW, 24)).resize((RW, ext + 60)).filter(ImageFilter.GaussianBlur(20))
    bot = im.crop((0, im.height - 24, RW, im.height)).resize((RW, RH - im.height - ext + 60)).filter(ImageFilter.GaussianBlur(20))
    base = Image.new('RGB', (RW, RH)); base.paste(top, (0, 0)); base.paste(bot, (0, ext + im.height - 60))
    m = Image.new('L', (RW, im.height), 255); md = ImageDraw.Draw(m)
    for i in range(60):
        v = int(255 * i / 59); md.line((0, i, RW, i), fill=v); md.line((0, im.height - 1 - i, RW, im.height - 1 - i), fill=v)
    base.paste(im, (0, ext), m)
    return base


INK_T = (88, 44, 16)


def reel_overlay(big, small, size=120):
    im = Image.new('RGBA', (RW, RH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lines = big.split('\n'); y = 560 - (len(lines) - 1) * size * 0.62
    # 文字の後ろに白いやわらかい帯（読みやすさ）
    top = y - size * 0.85
    bot = y + size * 1.25 * (len(lines) - 1) + size * 0.75 + (len(small.split('\n')) * 70 + 50 if small else 0)
    mask = Image.new('L', (RW, RH), 0); ImageDraw.Draw(mask).rounded_rectangle((90, top, 990, bot), 50, fill=185)
    mask = mask.filter(ImageFilter.GaussianBlur(22))
    im = Image.new('RGBA', (RW, RH), (255, 250, 240, 255)); im.putalpha(mask); d = ImageDraw.Draw(im)
    for ln in lines:
        f = F(SERIF, size)
        while d.textlength(ln, font=f) > 880: f = F(SERIF, f.size - 4)
        text(d, (540, y), ln, f, INK_T, stroke=4, sfill=(255, 255, 255)); y += size * 1.25
    if small:
        y += 10
        for ln in small.split('\n'):
            text(d, (540, y), ln, F(SANS, 52), (176, 84, 20), stroke=4, sfill=(255, 255, 255)); y += 70
    text(d, (540, 1610), HANDLE, F(SANSR, 32), INK_T, stroke=3, sfill=(255, 255, 255))
    check('reel ' + big.replace('\n', ''), RW, RH, RSAFE, RAVOID)
    return im


def make_reel(out, shots, fps=30):
    tmp = tempfile.mkdtemp(); parts = []
    for i, sh in enumerate(shots):
        fr = os.path.join(tmp, f'f{i}.png'); reel_frame(sh['art']).save(fr)
        ov = os.path.join(tmp, f'o{i}.png'); reel_overlay(sh['big'], sh.get('small', ''), sh.get('size', 120)).save(ov)
        n = int(sh['dur'] * fps); mode = sh.get('mode', 'in')
        if mode == 'in':
            z = f"1+0.06*on/{n}"; x = "iw/2-(iw/zoom/2)"
        elif mode == 'out':
            z = f"1.06-0.06*on/{n}"; x = "iw/2-(iw/zoom/2)"
        else:
            z = "1.07"; x = f"(iw-iw/zoom)*(0.2+0.6*on/{n})"
        y = f"(ih-ih/zoom)*{sh.get('fy', 0.7)}"
        vf = (f"[0:v]scale={RW*2}:{RH*2},zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={RW}x{RH}:fps={fps},setsar=1[v];"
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


def reel_cover():
    """リールの表紙（1080×1920）：dot の文字入り表紙を中央に。一覧の3:4でも題名が切れない"""
    im = Image.open(SRC + '03_toji_cover.png').convert('RGB')
    base = reel_frame('03_toji_art.png'); base.paste(im, (0, (RH - im.height) // 2))
    return base


if __name__ == '__main__':
    out = []
    for key, pre in (('ippaku', 'c1'), ('jikoku', 'c2')):
        st = STARS[key]
        cov = Image.open(SRC + st['cover']).convert('RGB'); out.append(save(cov, pre + 'a'))
        out.append(save(slide_compass(key), pre + 'b'))
        out.append(save(slide_months(key), pre + 'c'))
        out.append(save(slide_years(key), pre + 'd'))
    reel_cover().save(f'{OUT}/r1_cover.jpg', quality=92)
    A = '03_toji_art.png'
    make_reel(f'{OUT}/r1.mp4', [
        {'art': A, 'dur': 2.1, 'big': 'なぜ冬至に\nゆず湯？', 'small': '12月22日（火）は冬至', 'mode': 'in'},
        {'art': A, 'dur': 2.1, 'big': '冬至＝湯治\n柚子＝融通', 'small': '語呂合わせと言われています', 'size': 112, 'mode': 'pan'},
        {'art': A, 'dur': 2.1, 'big': '冬至のあとは\n昼がのびる', 'small': '新しい年の準備を始める合図に', 'size': 112, 'mode': 'in'},
        {'art': A, 'dur': 2.4, 'big': '2027年の\n吉方位は？', 'small': '星ごとに連載中\nプロフィールのリンクから', 'size': 112, 'mode': 'out'},
    ])
    grid_preview([f'{OUT}/r1_cover.jpg', f'{OUT}/c1a.jpg', f'{OUT}/c2a.jpg'], f'{OUT}/_grid_check.jpg')
    print('\n'.join(out))
