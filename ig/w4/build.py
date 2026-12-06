# 2026-12-06 第4週（12/7〜12/13）。【11/26 方針変更】：リール3本（お試し2）＋ナビ子が主役2本＋保存したくなるカルーセル2本
# 使い方: cd kippoui-hikkoshi && python3 ig/w4/build.py [r1 r2 r3]
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT); sys.path.insert(0, 'ig/tool')
from reel import make

OUT = 'ig/w4'
B = 'ig/tool/base/'; O = 'ig/tool/offshot/'


def S(src, dur, big='', small='', mode='in', fy=0.4):
    return {'src': src, 'dur': dur, 'big': big, 'small': small, 'mode': mode, 'fy': fy}


REELS = {
    # 12/7 お試しリール 金運：玄関の靴
    'r1': [S(B + 'guide-key.png', 2, '玄関の靴、\n何足出てる？', '', 'in', 0.25),
           S(B + 'guide-smile.png', 2, '玄関は\n運の入り口', '風水ではそう言われます', 'pan', 0.3),
           S(O + 'winter-flowers.png', 2, '出すのは\n1人1足まで', 'ほかは靴箱へ', 'in', 0.15),
           S(B + 'guide-key.png', 2.5, 'たたきも\nさっと拭く', '保存して、帰ったらチェック', 'out', 0.3)],
    # 12/10 リール（共同投稿）恋愛：贈り物の色
    'r2': [S(O + 'gift-wrapping.png', 2, '贈り物、\n何色で包む？', '', 'in', 0.2),
           S(O + 'gift-wrapping.png', 2, 'ピンク', '恋愛運の色と言われます', 'pan', 0.45),
           S(B + 'guide-smile.png', 2, 'オレンジ', '人間関係・良縁の色とも', 'in', 0.25),
           S(O + 'gift-wrapping.png', 2.5, '黄色', '金運の色。保存して、選ぶときに', 'out', 0.3)],
    # 12/12 お試しリール 金運：財布のレシート
    'r3': [S(B + 'snow-evening-coat.png', 2, '財布のレシート、\n何枚ある？', '', 'in', 0.25),
           S(B + 'guide-smile.png', 2, '入れっぱなしは\n金運に×', '風水ではそう言われます', 'pan', 0.3),
           S(O + 'winter-harbor.png', 2, 'お札の場所が\nなくなるから', 'とも言われます', 'in', 0.15),
           S(B + 'snow-evening-coat.png', 2.5, '帰ったら\n出すだけ', '保存して、今日から', 'out', 0.3)],
}

COVERS = {'covers': [
    {'id': 'd2a', 'src': O + 'winter-harbor.png', 'q': '12月は、<em>東西南北に注意？</em>'},
    {'id': 'd3a', 'src': O + 'gift-wrapping.png', 'q': 'ベッド、<em>ドアから見える？</em>'},
    {'id': 'd5a', 'src': O + 'winter-flowers.png', 'q': '水回り、<em>金運に関係ある？</em>'},
    {'id': 'd7a', 'src': B + 'shrine-winter-pray.png', 'q': '今日から、<em>お正月の準備？</em>'},
]}

CARDS = {'slides': [
    {'id': 'd2b', 'cat': '方角の基本', 'sub': '保存版', 'title': '12月7日〜1月4日<br><em>注意の方角</em>', 'size': 66, 'navi': 'n3',
     'body': {'type': 'list', 'big': True, 'red': True, 'items': [
         ['東・西・南', '今月の方位盤で注意とされる方角'],
         ['北', '年の方位盤で注意（2月3日まで）'],
         ['残るのは斜めの4方向', 'どれがいいかは生年月日で変わります']]}},
    {'id': 'd3b', 'cat': '恋愛運', 'sub': '保存版', 'title': '寝室の風水<br><em>ベッドの置き方</em>', 'size': 68, 'navi': 'n5',
     'body': {'type': 'list', 'big': True, 'items': [
         ['ドアの対角線に置く', 'ドアの正面・直線上は避けたい'],
         ['枕側を壁につける', '頭を守ると言われます'],
         ['寝姿を鏡にうつさない', '鏡は位置を変えるか布をかける']]}},
    {'id': 'd5b', 'cat': '金運', 'sub': '保存版', 'title': '金運と水回り<br><em>3つの習慣</em>', 'size': 70, 'navi': '02',
     'body': {'type': 'list', 'big': True, 'items': [
         ['ふたを閉めて流す', 'トイレの風水でよく言われます'],
         ['トイレの床を拭く', 'お金の流れがよくなると言われます'],
         ['洗い物をためない', 'キッチンのぬめりも金運に×']]}},
    {'id': 'd7b', 'cat': '季節', 'sub': '保存版', 'title': '12月13日は<br><em>正月事始め</em>', 'size': 70, 'navi': 'n1',
     'body': {'type': 'list', 'big': True, 'red': True, 'items': [
         ['お正月の準備を始める日', '年神様を迎えるために家を清めます'],
         ['すす払い（大掃除）', '江戸城のすす払いが12月13日でした'],
         ['もとは「鬼宿日」という吉日', '婚礼以外は何事にも吉とされた日']]}},
]}

if __name__ == '__main__':
    tmp = os.environ.get('TMPDIR', '/tmp')
    json.dump(COVERS, open(f'{tmp}/w4_covers.json', 'w'), ensure_ascii=False)
    json.dump(CARDS, open(f'{tmp}/w4_cards.json', 'w'), ensure_ascii=False)
    only = sys.argv[1:]
    if not only:
        subprocess.run(['python3', 'ig/tool/render_cover.py', f'{tmp}/w4_covers.json', OUT], check=True)
        subprocess.run(['python3', 'ig/tool/render.py', f'{tmp}/w4_cards.json', OUT], check=True)
    for k, shots in REELS.items():
        if only and k not in only:
            continue
        make(f'{OUT}/{k}.mp4', shots); print('ok', k)
