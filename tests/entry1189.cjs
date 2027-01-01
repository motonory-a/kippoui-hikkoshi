const {chromium}=require("playwright"),fs=require("fs"),assert=require("node:assert/strict"),path=require("path");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
 try{
 for(const width of [320,360,393]){
  const p=await browser.newPage({viewport:{width,height:758},serviceWorkers:"block"});
  p.setDefaultTimeout(4200);
  const errors=[];
  p.on("pageerror",e=>{errors.push(e.message);console.error(e.message.slice(0,120))});
  await p.route('**/*',r=>{
   const u=new URL(r.request().url()),f=path.resolve('.'+decodeURIComponent(u.pathname)+(u.pathname.endsWith('/')?'index.html':''));
   if(u.host!=='local.test'||!f.startsWith(process.cwd()+'/')||!fs.existsSync(f)||!fs.statSync(f).isFile()) return r.abort();
   return r.fulfill({path:f});
  });
  const go=async(url='/')=>p.goto('https://local.test'+url,{waitUntil:'domcontentloaded'}),l=s=>p.locator(s).first(),click=s=>l(s).evaluate(b=>b.click());
  const measure=async s=>console.log(width,s,await p.evaluate(sel=>[document.body.scrollHeight,document.documentElement.scrollWidth,Math.ceil((document.querySelector(sel).getBoundingClientRect().top+scrollY)/758)],s));
  await p.clock.setFixedTime(new Date("2027-01-01T03:00:00Z"));await go();
  await click('#quickGo');
  if(!process.env.BEFORE)await click('#saveLocal');
  const year='#birth [data-bp=y]';
  await l(year).fill('2000');await p.selectOption('#birth [data-bp=m]','2');await p.selectOption('#birth [data-bp=d]','29');
  await click('#quickGo');await measure('#quickGo');
  assert.match(await l('#quick').innerText(),/九紫火星/);
  await l(year).fill('2027');await p.selectOption('#birth [data-bp=m]','12');await p.selectOption('#birth [data-bp=d]','31');await click('#quickGo');
  assert.match(await l('#err1').innerText(),/未来/);
  const stale=await l('#quick').innerText();
  await click('[data-v=corp]');await click('#quickGo');await click('[data-v=person]');
  const err=await l('#err1').innerText();console.log(width,!!stale,err);
  if(process.env.BEFORE)continue;
  assert.equal(stale+err,'');
  await click('#kyMore');await click('[data-k="1"]');await click('#calToday');
  assert.match(await l('.kynav').innerText(),/2027年1月/);
  await p.waitForTimeout(500);
  assert.equal(await p.evaluate(()=>localStorage.getItem(STORE)),null);
  assert.deepEqual(errors,[]);
  await p.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
