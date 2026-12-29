const assert=require('node:assert/strict'), {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch();
 try {
 for(const file of ['index.html','preview.html']){
  const p=await browser.newPage({viewport:{width:360,height:720}});
  const errors=[]; p.on('pageerror',e=>errors.push(e.message));
  await p.route('**/*',r=>r.request().url()==='https://local.test/'?r.fulfill({path:file}):r.abort());
  await p.goto('https://local.test/');
  const note=await p.locator('.hint:has(#forget)').innerText();
  for(const word of ['家族','現在地','国土地理院','縮尺','ブラウザ','入力欄の下'])assert.ok(note.includes(word));
  assert.ok(!note.includes('どこにも'));
  await p.evaluate(()=>{bdMount('birth','2001-01-02');autoSave()});
  assert.match(await p.innerText('#saved'),/ブラウザに保存/);
  await p.reload();assert.equal(await p.evaluate(()=>loadSaved().birth),'2001-01-02');
  await p.evaluate(()=>{
   navigator.geolocation.getCurrentPosition=done=>window.finish=done;
   $('gpsBtn').click();queueSave();$('forget').click();
   window.finish({coords:{latitude:0,longitude:0}});
  });
  await p.waitForTimeout(500);
  assert.equal(await p.evaluate(()=>localStorage.getItem(STORE)),null);
  await p.evaluate(()=>{Storage.prototype.setItem=Storage.prototype.removeItem=()=>{throw Error()};autoSave()});
  assert.match(await p.innerText('#saved'),/保存できません/);
  await p.evaluate(()=>$('forget').click());assert.match(await p.innerText('#err'),/消せません/);
  assert.deepEqual(errors,[]);console.log(file,'ok');await p.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
