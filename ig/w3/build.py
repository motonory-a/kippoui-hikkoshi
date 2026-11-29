# 2026-11-29 第3週（11/30〜12/6）。【11/26 方針変更】に合わせ、リール3本＋ナビ子が主役の投稿2本＋保存したくなるカルーセル2本
# 使い方: cd kippoui-hikkoshi && python3 ig/w3/build.py
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT); sys.path.insert(0, 'ig/tool')
from reel import make

OUT = 'ig/w3'
B = 'ig/tool/base/'; O = 'ig/tool/offshot/'


def S(src, dur, big='', small='', mode='in', fy=0.4):
    return {'src': src, 'dur': dur, 'big': big, 'small': small, 'mode': mode, 'fy': fy}


REELS = {
    # 11/30 お試しリール 金運：12月の財布の日
    'r1': [S(B + 'guide-smile.png', 2.5, '財布、\nいつ新しくする？', '', 'in', 0.3),
           S(B + 'guide-key.png', 2, '12月16日（水）', '暦の上で最上の吉日\nと言われる「天赦日」', 'pan', 0.3),
           S(B + 'guide-smile.png', 2, '一粒万倍日とも\n重なる日', '始めるのにいい日と言われます', 'in', 0.2),
           S(B + 'guide-key.png', 2, '保存して、\nカレンダーに', '12月1日・2日も一粒万倍日', 'out', 0.3)],
    # 12/3 リール（共同投稿）恋愛：冬のおでかけと方角
    'r2': [S(O + 'evening-lights.png', 2.5, '冬のデート、\nどの方角へ行く？', '', 'in', 0.2),
           S(B + 'snow-evening-coat.png', 2, 'いい方角への\nおでかけも開運に', '九星気学の「吉方位旅行」', 'pan', 0.3),
           S(O + 'evening-lights.png', 2, '日帰りより\n泊まりがいい', 'とも言われます', 'in', 0.15),
           S(B + 'snow-evening-coat.png', 2, 'あなたの\nいい方角は？', 'プロフィールのリンクから無料', 'out', 0.3)],
    # 12/5 お試しリール 恋愛・暮らし：寝室の鏡
    'r3': [S(O + 'window-reading.png', 2.5, '寝室の鏡、\nどこにある？', '', 'in', 0.2),
           S(B + 'guide-smile.png', 2, '寝姿がうつるのは\nNG', '風水ではそう言われます', 'pan', 0.3),
           S(O + 'winter-flowers.png', 2, '動かせないなら\n布を1枚', '寝るときだけでOK', 'in', 0.15),
           S(O + 'window-reading.png', 2, '保存して、\n今夜チェック', '', 'out', 0.2)],
}

COVERS = {'covers': [
    {'id': 'd2a', 'src': O + 'winter-flowers.png', 'q': 'お正月の赤い実、<em>見分けられる？</em>'},
    {'id': 'd3a', 'src': B + 'guide-key.png', 'q': '引越しの日、<em>どう決める？</em>'},
    {'id': 'd5a', 'src': B + 'shrine-winter-pray.png', 'q': '冬至の日、<em>何を食べる？</em>'},
    {'id': 'd7a', 'src': B + 'snow-evening-coat.png', 'q': '明日から、<em>方角が変わる？</em>'},
]}

CARDS = {'slides': [
    {'id': 'd2b', 'cat': '季節', 'sub': '保存版', 'title': 'お正月の<br>赤い実<br><em>3つの名前</em>', 'size': 70, 'navi': 'n5',
     'body': {'type': 'list', 'big': True, 'red': True, 'items': [
         ['南天（なんてん）', '「難を転ずる」で縁起がいいと言われます'],
         ['千両（せんりょう）', '赤い実が、葉の上につきます'],
         ['万両（まんりょう）', '赤い実が、葉の下にさがります']]}},
    {'id': 'd3b', 'cat': '引越しの基本', 'sub': '保存版', 'title': '引越しの日<br>決め方<br><em>3ステップ</em>', 'size': 70, 'navi': '02',
     'body': {'type': 'list', 'big': True, 'items': [
         ['年の方角を見る', '引越しでいちばん大事と言われます'],
         ['月の方角も見る', '悪い方角が重ならない月を選びます'],
         ['日取りを選ぶ', '大安や一粒万倍日を選ぶ人も']]}},
    {'id': 'd5b', 'cat': '季節', 'sub': '保存版', 'title': '冬至は<br>12月22日<br><em>3つの習わし</em>', 'size': 70, 'navi': 'n1',
     'body': {'type': 'list', 'big': True, 'red': True, 'items': [
         ['ゆず湯', '「冬至」と「湯治」。ゆずは「融通」にも'],
         ['かぼちゃ', '関西では「なんきん」とも呼びます'],
         ['「ん」のつく食べ物', '金運・幸運がつくという言い伝え']]}},
    {'id': 'd7b', 'cat': '方角の基本', 'sub': '保存版', 'title': '12月の方角は<br><em>12月7日</em>から', 'size': 70, 'navi': 'n3',
     'body': {'type': 'list', 'big': True, 'items': [
         ['12月7日は「大雪」', '二十四節気のひとつです'],
         ['月の方角が切り替わる', '九星気学では、月は節入りで変わります'],
         ['年の方角はそのまま', '2027年の立春（2月4日）まで']]}},
]}

if __name__ == '__main__':
    json.dump(COVERS, open('/tmp/w3_covers.json', 'w'), ensure_ascii=False)
    json.dump(CARDS, open('/tmp/w3_cards.json', 'w'), ensure_ascii=False)
    subprocess.run(['python3', 'ig/tool/render_cover.py', '/tmp/w3_covers.json', OUT], check=True)
    subprocess.run(['python3', 'ig/tool/render.py', '/tmp/w3_cards.json', OUT], check=True)
    for k, shots in REELS.items():
        if len(sys.argv) > 1 and k not in sys.argv[1:]:
            continue
        make(f'{OUT}/{k}.mp4', shots); print('ok', k)
