# 2026-12-13 第5週（12/14〜12/20）
# 作業ボードの決まり（12/16まではフィードは全部リール、12/17からカルーセル週1〜2本、トライアルリールは使わない）に合わせて
# リール5本＋カルーセル2本（12/17・12/20）。トライアルリールは「フォロワー数の条件を満たさない」で2回とも失敗したため使わない。
# 使い方: cd kippoui-hikkoshi && python3 ig/w5/build.py [r1 r2 ...]
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT); sys.path.insert(0, 'ig/tool')
from reel import make

OUT = 'ig/w5'
B = 'ig/tool/base/'; O = 'ig/tool/offshot/'


def S(src, dur, big='', small='', mode='in', fy=0.4):
    return {'src': src, 'dur': dur, 'big': big, 'small': small, 'mode': mode, 'fy': fy}


REELS = {
    # 12/14(月) 引越しの基本：料金が高い時期・安くするコツ（新オフショット：冬の列車旅）
    'r1': [S(O + 'winter-train.png', 2, '引越し、いつが\nいちばん高い？', '', 'in', 0.2),
           S(O + 'winter-train.png', 2, '3月下旬〜\n4月はじめ', '新生活の引越しが集中します', 'pan', 0.3),
           S(B + 'guide-smile.png', 2, '土日・祝日も\n高め', '平日のほうが安い傾向です', 'in', 0.25),
           S(B + 'guide-key.png', 2.5, '安くするなら\n平日の午後', '時間をまかせる「フリー便」も', 'out', 0.3)],
    # 12/15(火) 金運：明日12/16は今年最後の天赦日（新オフショット：陶芸の休日）
    'r2': [S(O + 'pottery-holiday.png', 2, '明日12月16日は\n何の日？', '', 'in', 0.2),
           S(O + 'pottery-holiday.png', 2, '今年最後の\n天赦日', '一粒万倍日とも重なります', 'pan', 0.3),
           S(B + 'guide-smile.png', 2, '新しいことを\n始めるといい日', '財布の新調にも、と言われます', 'in', 0.25),
           S(O + 'pottery-holiday.png', 2.5, '借りることは\n避けたい日とも', '保存して、明日の予定に', 'out', 0.3)],
    # 12/16(水) 恋愛運：部屋の東南
    'r3': [S(O + 'evening-lights.png', 2, '部屋の東南、\n散らかってない？', '', 'in', 0.2),
           S(B + 'guide-smile.png', 2, '東南は\nご縁の方位', '風水ではそう言われます', 'pan', 0.3),
           S(O + 'evening-lights.png', 2, '散らかると\n恋愛運が下がる', 'とも言われます', 'in', 0.25),
           S(B + 'guide-smile.png', 2.5, 'まずは東南を\n片付ける', '明日は、恋愛運の花の話', 'out', 0.3)],
    # 12/18(金) 季節：12/22は冬至（共同投稿 @nigihayahi03）
    'r4': [S(B + 'shrine-winter-pray.png', 2, '1年でいちばん\n夜が長い日は？', '', 'in', 0.25),
           S(B + 'snow-evening-coat.png', 2, '12月22日（火）\n冬至', '昼がいちばん短い日', 'pan', 0.3),
           S(B + 'guide-smile.png', 2, '一陽来復', 'この日から運が上向くとされます', 'in', 0.25),
           S(B + 'shrine-winter-pray.png', 2.5, 'ゆず湯に入る', '邪気を払うと言われます', 'out', 0.3)],
    # 12/19(土) 金運：冷蔵庫の扉
    'r5': [S(O + 'window-reading.png', 2, '冷蔵庫の扉、\n何枚貼ってる？', '', 'in', 0.2),
           S(B + 'guide-smile.png', 2, '扉に貼るのは\n金運に×', '風水ではそう言われます', 'pan', 0.3),
           S(O + 'gift-wrapping.png', 2, '期限切れの\n食材も×', '冷蔵庫の運気を下げるとも', 'in', 0.2),
           S(B + 'guide-key.png', 2.5, 'メモは\n扉の外へ', '大掃除のついでに、保存して', 'out', 0.3)],
}

COVERS = {'covers': [
    {'id': 'd4a', 'src': O + 'winter-flowers.png', 'q': '恋愛運の花、<em>どこに飾る？</em>'},
    {'id': 'd7a', 'src': B + 'snow-evening-coat.png', 'q': '冬至の「ん」、<em>いくつ言える？</em>'},
]}

CARDS = {'slides': [
    {'id': 'd4b', 'cat': '恋愛運', 'sub': '保存版', 'title': '恋愛運の花<br><em>3つのコツ</em>', 'size': 70, 'navi': 'n5',
     'body': {'type': 'list', 'big': True, 'items': [
         ['部屋の東南か寝室に', '東南はご縁の方位と言われます'],
         ['ピンクの花を選ぶ', 'ガーベラ・バラ・チューリップなど'],
         ['しおれたら早めに交換', 'ドライフラワーはほこりに注意']]}},
    {'id': 'd7b', 'cat': '季節', 'sub': '保存版', 'title': '冬至は<br><em>「ん」で運盛り</em>', 'size': 70, 'navi': 'n1',
     'body': {'type': 'list', 'big': True, 'items': [
         ['なんきん（かぼちゃ）', '「ん」が2つ。冬至の定番です'],
         ['れんこん・にんじん・だいこん', 'おかずや汁物に入れやすい'],
         ['ぎんなん・うどん', '運を呼び込むと言われます']]}},
]}

if __name__ == '__main__':
    tmp = os.environ.get('TMPDIR', '/tmp')
    json.dump(COVERS, open(f'{tmp}/w5_covers.json', 'w'), ensure_ascii=False)
    json.dump(CARDS, open(f'{tmp}/w5_cards.json', 'w'), ensure_ascii=False)
    only = sys.argv[1:]
    if not only:
        subprocess.run(['python3', 'ig/tool/render_cover.py', f'{tmp}/w5_covers.json', OUT], check=True)
        subprocess.run(['python3', 'ig/tool/render.py', f'{tmp}/w5_cards.json', OUT], check=True)
    for k, shots in REELS.items():
        if only and k not in only:
            continue
        make(f'{OUT}/{k}.mp4', shots); print('ok', k)
