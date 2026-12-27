const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{});
for(const [w,h] of [[320,568],[390,844],[1024,800]]){const p=await b.newPage({viewport:{width:w,height:h},timezoneId:'Asia/Tokyo'});const er=[];p.on('pageerror',e=>er.push(e.message));
await p.clock.setFixedTime(new Date('2027-02-28T09:00:00+09:00'));
await p.route('**/*',r=>r.request().url()==='https://local.test/'?r.fulfill({path:'index.html'}):r.abort());await p.goto('https://local.test/');
await p.waitForSelector('#kyToday .kyd');let x=await p.innerText('#kyToday');assert(/2027年2月28日\(日\)/.test(x)&&/仏滅/.test(x)&&/天赦日/.test(x)&&/寅の日/.test(x),x);
await p.click('#kyMore');assert.equal(await p.locator('.kyg button').count(),28);await p.click('.kynav [data-k="1"]');assert.equal(await p.locator('.kyg button').count(),31);await p.click('.kyg button[aria-label^="3月7日"]');assert(/一粒万倍日/.test(await p.innerText('#kySelBox')));
await p.evaluate(()=>{bdMount('birth','1986-06-10');document.getElementById('form').dispatchEvent(new Event('change',{bubbles:true}))});await p.click('#yakuSeg [data-v=m]');x=await p.innerText('#yakuOut');assert(/2027年.*42歳[\s\S]*本厄\(大厄\)/.test(x),x);assert(/この日の吉方位/.test(await p.innerText('#kyToday')));
await p.waitForTimeout(600);await p.reload();await p.waitForSelector('#yakuOut .yk');
const wide=await p.evaluate(()=>document.documentElement.scrollWidth);assert(wide<=w,'横はみ出し '+wide);
await p.click('#modeSeg [data-v=corp]');await p.waitForTimeout(50);assert(/個人/.test(await p.innerText('#yakuOut')));await p.click('#modeSeg [data-v=person]');
if(process.env.SHOT&&w===390){await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:process.env.SHOT+'0.png'});await p.evaluate(()=>document.getElementById('koyomi').scrollIntoView());await p.screenshot({path:process.env.SHOT+'1.png'});await p.click('#kyMore');await p.evaluate(()=>document.getElementById('kyCal').scrollIntoView());await p.screenshot({path:process.env.SHOT+'2.png'});await p.evaluate(()=>document.getElementById('yaku').scrollIntoView());await p.screenshot({path:process.env.SHOT+'3.png'})}
assert.deepEqual(er,[]);console.log(w,'合格');await p.close()}
await b.close()})();
