const {readFileSync} = require('node:fs');
const assert = require('node:assert/strict');
for (const page of ['index.html','preview.html']) {
  const html=readFileSync(page,'utf8');
  assert.match(html,/any:\[5,700\]/);
  assert.match(html,/5〜700kmで探す/);
  assert.match(html,/best.place.km>25\)return null/);
  assert.doesNotMatch(html,/mapLink\(kt|月内なら可|近くの陸地|災難を受け|体調や自分自身|判断を誤り|記憶を消す|最短で動く/);
}
console.log('2 pages OK');
