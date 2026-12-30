// From the repository root, run node tests/newyear1000.cjs with Playwright.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
 try{
  for(const [i,timezoneId] of ['Asia/Tokyo','Pacific/Honolulu'].entries()){
   const p=await browser.newPage({timezoneId,viewport:{width:i?390:320,height:800},serviceWorkers:'block'});
   p.setDefaultTimeout(4000);
   const errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   await p.route('**/*',r=>{
    const u=new URL(r.request().url()),f=path.resolve('.'+u.pathname);
    if(u.hostname!=='local.invalid'||!f.startsWith(process.cwd()+'/')||!fs.existsSync(f)||!fs.statSync(f).isFile())return r.abort();
    return r.fulfill({path:f});
   });
   const url='https://local.invalid/index.html';
   async function wake(d){
    await p.clock.setFixedTime(new Date('2027-01-'+String(d).padStart(2,'0')+'T00:00:02'+offset));
    await p.evaluate(d=>{
     const ev=['visibilitychange','pageshow','focus'][d%3];
     (ev==='visibilitychange'?document:window).dispatchEvent(new Event(ev));
    },d);
   }
   const offset='+09:00';
   await p.clock.install({time:new Date('2026-12-31T23:59:35'+offset)});
   await p.clock.pauseAt(new Date('2026-12-31T23:59:58'+offset));
   await p.goto(url);
   await p.clock.runFor(100);
   await p.evaluate(()=>document.querySelector('#kyMore').click());
   assert.equal(await p.locator('#kyCal .td').getAttribute('aria-label').then(x=>x.includes('12月31日')),true);
   await p.clock.runFor(2300);
   const check=async d=>{
    const b=p.locator('#kyCal .td');
    assert((await b.getAttribute('aria-label')).includes('1月'+d+'日'));
    assert((await p.textContent('#kyToday')).includes('1月'+d+'日'));
   };
   await check(1);
   await p.evaluate(()=>{
    document.querySelector('#birth input').value='1990';
    for(const s of ['m','d'])document.querySelector('#birth [data-bp='+s+']').value='1';
    document.querySelector('#quickGo').click();
    document.querySelectorAll('#kyCal [data-j]')[19].click();
   });
   await p.fill('#addrFrom','新宿区');
   await p.clock.runFor(400);
   await p.evaluate(()=>{
    document.querySelector('#suggFrom div').click();
    document.querySelector('#go').click();
    document.querySelectorAll('#months .mrow')[4].click();
    document.querySelector('#birth input').value='199';
   });
   const month=()=>p.textContent('#months .sel .ml b');
   const saved=await month();
   for(let d=1;d<=11;d++){
    await wake(d);
    await check(d);
    assert((await p.locator('#kyCal .on[data-j]').getAttribute('aria-label')).includes('1月20日'));
    assert.equal(await p.inputValue('#birth input'),'199');
    assert.equal(await month(),saved);
    assert.equal(await p.evaluate(()=>STATE.T===todayJ()),true);
   }

   // 旧プレビューには暦がないが、住所からの候補は同じく日付依存。
   await p.evaluate(()=>localStorage.clear());
   await p.clock.setFixedTime(new Date('2026-12-31T23:59:58+09:00'));
   await p.goto('https://local.invalid/preview.html');
   await p.evaluate(()=>{
    document.querySelector('#birth input').value='1990';
    for(const s of ['m','d'])document.querySelector('#birth [data-bp='+s+']').value='1';
    document.querySelector('#quickGo').click();
   });
   await p.fill('#addrFrom','新宿区');
   await p.clock.runFor(400);
   await p.evaluate(()=>{
    document.querySelector('#suggFrom div').click();
    document.querySelector('#go').click();
    document.querySelectorAll('#months .mrow')[4].click();
    document.querySelector('#birth input').value='199';
   });
   const preview=await month();
   for(let d=1;d<=11;d++){
    await wake(d);
    assert.equal(await p.inputValue('#birth input'),'199');
    assert.equal(await month(),preview);
    assert.equal(await p.evaluate(()=>STATE.T===todayJ()),true);
   }
   assert.deepEqual(errors,[]);
   console.log(timezoneId,'PASS Dec 31 -> Jan 1 (timer), Jan 1-11 (wake), selections');
   await p.close();
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
