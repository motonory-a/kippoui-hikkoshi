// From repo root, with Playwright and CHROMIUM. No external requests.
const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM});
 try{
 for(const [width,height] of [[320,568],[390,844],[430,932],[360,800],[1024,800]]){
  const p=await b.newPage({viewport:{width,height}});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  await p.route('**/*',r=>r.request().url()==='https://local.test/'?r.fulfill({path:'index.html'}):r.abort());
  await p.goto('https://local.test/');
  const go=p.locator('a[href="#tips"]'),btn=p.locator('#tips button.foldHead');
  async function check(label){
    await p.waitForTimeout(550);
    const ok=await p.locator('#tips li').first().isVisible();
    console.log(width,label,ok);
    assert(ok);
    assert.equal(await btn.getAttribute('aria-expanded'),'true');
    assert.equal(await p.locator('#tips li').count(),5);
    const rect=await btn.boundingBox(),item=await p.locator('#tips li').first().boundingBox();
    console.log(rect.y,item.y+item.height);
    assert(rect.y>=0&&rect.y<40&&item.y>=0&&item.y+item.height<=height);
  }
  await go.click();await check('first');
  assert(await p.locator('#result').isHidden());
  await btn.click();await go.click();await check('same hash');
  await p.reload();await check('reload');
  await p.goto('https://local.test/');
  await p.click('#modeSeg [data-v=corp]');
  await p.evaluate(()=>{bdMount('found','2010-05-06');PICK.From={lat:35.68,lon:139.76,label:'テスト地点'}});
  await p.click('#quickGo');
  await p.click('#go');
  await p.locator('#result').waitFor({timeout:5000});
  await go.click();await check('result');
  assert(await p.locator('#result').isVisible());
  await p.reload();await p.waitForTimeout(2200);await check('result reload');
  await p.goto('https://local.test/#form');await p.waitForTimeout(100);
  assert.equal(await p.evaluate(()=>history.scrollRestoration),'auto');
  assert.deepEqual(errors,[]);
  await p.close();
 }
 }finally{await b.close()}
})();
