// Local-only. Never dispatch a mailto: action.
const {chromium}=require('playwright'),a=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM});
 try{
 for(const width of [320,360,390,480,481,768,1024]){
  const p=await b.newPage({viewport:{width,height:780},isMobile:true,hasTouch:true,serviceWorkers:'block'});
  await p.route('**/*',r=>r.request().url()==='https://local.test/'?r.fulfill({path:'index.html'}):r.abort());
  await p.goto('https://local.test/');
  const form=p.locator('.bar a[href="#form"]'),mail=p.locator('footer a[href^="mailto:"]');
  a.equal(await form.textContent(),'方位を調べる');
  a.equal(await mail.count(),1);
  a.equal(await mail.getAttribute('href'),'mailto:'+await mail.textContent());
  await mail.click({trial:true});
  const m=await p.evaluate(()=>{
   const nodes=[...document.querySelectorAll('.links a,#copyUrl,#forget,footer a[href^="mailto:"]')].filter(e=>e.offsetWidth);
   const bad=nodes.filter(e=>e.getBoundingClientRect().height<44||parseFloat(getComputedStyle(e).fontSize)<14);
   return [document.documentElement.scrollWidth-innerWidth,bad.length];
  });
  a.deepEqual(m,[0,0],width+' overflow or undersize '+m);
  await p.locator('.links a[href="#koyomi"]').tap();
  a.equal(await p.evaluate(()=>location.hash),'#koyomi');
  const target=await form.isVisible()?form:p.locator('.cta[href="#form"]');
  await target.tap();
  a.equal(await p.evaluate(()=>location.hash),'#form');
  await p.waitForFunction(()=>document.querySelector('#form').getBoundingClientRect().top<innerHeight);
  console.log(width,'OK',await form.isVisible()?'nav':'cta');
  await p.close();
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
