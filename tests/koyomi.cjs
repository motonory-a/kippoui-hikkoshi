// 暦の計算を、公開されている2027年の一覧と全部照らし合わせる
const fs=require('fs'),assert=require('node:assert/strict');
const t=fs.readFileSync('index.html','utf8');
const cut=(a,b)=>{const i=t.indexOf(a);assert(i>=0,a);return t.slice(i,t.indexOf(b,i))};
const src=cut('// ===== 九星気学 計算コア =====','</script>')+cut('// ===== 毎日の暦','// ===== 毎日の暦の画面');
const {koyomi,jdn,fromJdn,yakudoshi,kyureki}=new Function(src+';return {koyomi,jdn,fromJdn,yakudoshi,kyureki}')();
const L=s=>s.split(' ').flatMap((x,i)=>x.split(',').map(d=>(i+1)+'/'+d));
const REF={ // 出典 bestcalendar.jp/2027/taian ・ /butsumetsu
'大安':L('2,13,19,25,31 6,11,17,23 1,7,11,17,23,29 4,9,15,21,27 3,7,13,19,25,31 5,11,17,23,29 9,15,21,27 6,12,18,24,30 4,10,16,22,28 2,8,14,20,26,30 5,11,17,23,28 4,10,16,22'),
'仏滅':L('1,7,12,18,24,30 5,10,16,22,28 6,10,16,22,28 3,8,14,20,26 2,6,12,18,24,30 10,16,22,28 8,14,20,26 1,5,11,17,23,29 3,9,15,21,27 1,7,13,19,25,29 4,10,16,22 3,9,15,21,27'),
'一粒万倍日':L('9,12,21,24 2,8,15,20,27 4,7,12,19,24,31 6,15,18,27,30 12,13,24,25 5,7,8,19,20 1,2,14,17,26,29 7,8,13,20,25 1,6,9,14,21,26 3,9,18,21,30 2,14,15,26,27 10,11,22,23'),
'天赦日':['2/28','4/29','5/15','7/14','9/26','12/11']};
let bad=0;
const fj=[];for(let J=jdn(2026,12,1);J<=jdn(2027,12,31);J++)if(koyomi(J).care.includes('不成就日')){const d=fromJdn(J);fj.push(d.y+'/'+d.m+'/'+d.d)}
if(fj.slice(0,8).join()!=='2026/12/6,2026/12/13,2026/12/21,2026/12/29,2027/1/6,2027/1/13,2027/1/21,2027/1/29'||fj.filter(x=>x.startsWith('2027')).length!==48){bad++;console.log('不成就日',fj.length,fj.slice(0,9))}
for(const k in REF){const got=[];for(let J=jdn(2027,1,1);J<=jdn(2027,12,31);J++){const o=koyomi(J);if(o.rk===k||o.good.includes(k)){const d=fromJdn(J);got.push(d.m+'/'+d.d)}}
 const miss=REF[k].filter(x=>!got.includes(x)),extra=got.filter(x=>!REF[k].includes(x));console.log(k,'一覧',REF[k].length,'計算',got.length,'足りない',miss.join(' '),'余分',extra.join(' '));bad+=miss.length+extra.length}
// 旧正月・2025年の閏6月
const ky=(y,m,d)=>{const q=kyureki(jdn(y,m,d));return (q.leap?'閏':'')+q.m+'/'+q.d};
for(const [y,m,d,e] of [[2025,1,29,'1/1'],[2026,2,17,'1/1'],[2027,2,7,'1/1'],[2028,1,27,'1/1'],[2025,7,25,'閏6/1'],[2026,9,25,'8/15'],[2027,9,15,'8/15']]){console.log(y,m,d,ky(y,m,d),e);if(ky(y,m,d)!==e)bad++}
for(const [b,s,e] of [[1987,'m','前厄'],[1986,'m','本厄'],[1985,'m','後厄'],[2003,'m','本厄'],[1967,'m','本厄'],[1995,'f','本厄'],[2009,'f','本厄'],[1991,'f','本厄'],[1996,'f','前厄'],[1990,'f','後厄'],[1980,'m',''],[1980,'f','']])if(yakudoshi(b,s,2027).t!==e){bad++;console.log('厄年',b,s,yakudoshi(b,s,2027))}
assert.equal(bad,0);console.log('暦と厄年 合格');
