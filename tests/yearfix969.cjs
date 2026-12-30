// From repository root: node tests/yearfix969.cjs (Playwright, Chromium). Local files only.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {readdirSync}=require('node:fs');
const municipal=readdirSync('.').find(f=>/^municipal-.*\.js$/.test(f));
assert(municipal);
async function enter(p, id, year, month, day) {
  await p.fill('#'+id+' input',String(year));
  for(const [part,value] of [['m',month],['d',day]])
    await p.selectOption('#'+id+' [data-bp='+part+']',String(value));
}
async function family(p) {
  await enter(p,'birth',1990,1,1);
  await p.click('#quickGo');
  await p.fill('#addrFrom','新宿区');
  await p.locator('#suggFrom div').first().click();
  await p.click('#go');
  await p.click('#famPlus');
}
async function run(browser,timezoneId,file) {
  const errors=[];
  const p=await browser.newPage({timezoneId,viewport:{width:390,height:844},isMobile:true,hasTouch:true,
    serviceWorkers:'block',reducedMotion:'reduce'});
  p.setDefaultTimeout(6000);
  p.on('pageerror',e=>errors.push(e.message));
  await p.route('**/*',r=>{
    const u=new URL(r.request().url());
    if(u.origin==='https://local.test' && ['/','/'+municipal].includes(u.pathname))
      return r.fulfill({path:u.pathname==='/'?file:municipal});
    return r.abort();
  });
  const at=t=>p.clock.setFixedTime(new Date(t+':00+09:00'));
  const records=()=>p.evaluate(()=>JSON.parse(localStorage['kaiun-hikkoshi-v1']).family?.map(f=>f.birth)||[]);
  const add=async()=>{await p.click('#famOk');return p.textContent('#famErr')};
  await at('2026-12-31T23:50');
  await p.goto('https://local.test/');
  await family(p);
  await enter(p,'fam',2027,1,1);
  const dec=await add();
  assert.deepEqual(await records(),[]);
  // Retry without touching the populated fields or reloading.
  await at('2027-01-01T00:00');
  const midnight=await add();
  const saved=await records();
  await at('2027-01-01T09:00');
  const still=await records();
  const fresh=[];
  for(const t of ['01T00:00','01T09:00','04T00:00','07T00:00','08T00:00']){
    await at('2027-01-'+t);
    await p.evaluate(()=>localStorage.clear());
    await p.reload();
    await family(p);
    await enter(p,'fam',2027,1,1);
    const message=await add();
    fresh.push(!message && (await records()).join()==='2027-01-01');
  }
  console.log(file,timezoneId, {dec,midnight,saved,still,fresh:fresh.filter(Boolean).length});
  assert.match(dec,/未来/);
  assert.equal(midnight,'');
  assert.deepEqual(saved,['2027-01-01']);
  assert.deepEqual(still,saved);
  assert(fresh.every(Boolean));
  await p.click('#famPlus');
  for(const [year,m,d,err] of [[2027,1,9,/未来/],[202,1,1,/4けた/],[20271,1,1,/4けた/],
    [1899,1,1,/1900/],[2027,2,29,/ありません/]]) {
    await enter(p,'fam',year,m,d);
    assert.match(await add(),err);
    assert.deepEqual(await records(),saved);
  }
  for(const id of ['birth','fam']){
    for(const [date,valid] of [['2027-01-08',true],['2027-01-09',false],['2024-02-29',true]]) {
      const result=await p.evaluate(([id,date])=>{bdMount(id,date);return bdRead(id,true)},[id,date]);
      if(valid)assert.equal(result.v,date);else assert.match(result.err,/未来/);
    }
  }
  assert.deepEqual(errors,[]);
  await p.close();
}
(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROMIUM});
  try {
    const results=[];
    for(const file of ['index.html','preview.html'])
      results.push(...await Promise.allSettled(['Asia/Tokyo','Pacific/Honolulu'].map(t=>run(b,t,file))));
    for(const r of results)if(r.status==='rejected')throw r.reason;
  } finally {await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
