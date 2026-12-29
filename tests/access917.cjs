// node tests/access917.cjs — local Chromium, no live sites, location or clipboard.
const assert = require('node:assert/strict');
const { chromium } = require('playwright');

async function enlarge(page) {
  // Snapshot first, including hidden steps. Otherwise inherited sizes double repeatedly.
  await page.evaluate(() => {
    const sizes = [...document.querySelectorAll('body *')]
      .filter(e => e instanceof HTMLElement)
      .map(e => [e, parseFloat(getComputedStyle(e).fontSize)]);
    for (const [el, size] of sizes) el.style.setProperty('font-size', size * 2 + 'px', 'important');
  });
}

async function measure(page, selectors) {
  return page.evaluate(css => {
    const errors = [];
    const rect = el => el.getBoundingClientRect();
    const inside = (a, b) => a.left >= b.left - 1 && a.right <= b.right + 1 &&
      a.top >= b.top - 1 && a.bottom <= b.bottom + 1;
    const nav = document.querySelector('.bar');
    const hero = document.querySelector('.heroTxt');
    const cta = document.querySelector('.cta');
    const top = document.querySelector('header.top');
    if (rect(nav).bottom > rect(hero).top + 1) errors.push('nav covers heading');
    if (rect(cta).bottom > rect(top).top + top.clientHeight + 1) errors.push('header cuts off CTA');
    if (Math.max(document.body.scrollWidth, document.documentElement.scrollWidth) > innerWidth + 1) errors.push('body overflows');
    for (const el of document.querySelectorAll(css)) {
      const b = rect(el);
      if (!b.width || !b.height) continue;
      const name = el.id || el.dataset.v || el.className || el.tagName;
      if (b.left < -1 || b.right > innerWidth + 1) errors.push(name + ' outside viewport');
      if (el.closest('.bar') && !inside(b, rect(nav))) errors.push(name + ' outside nav');
      if (el.closest('.seg') && !inside(b, rect(el.parentElement))) errors.push(name + ' outside switch');
      if (el.matches('input,select')) {
        const s = getComputedStyle(el);
        const ctx = document.createElement('canvas').getContext('2d');
        ctx.font = [s.fontWeight, s.fontSize, s.fontFamily].join(' ');
        const width = ctx.measureText(el.value || el.placeholder).width;
        if (width > el.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight) + 1)
          errors.push(name + ' date too narrow');
        continue;
      }
      // The animated shine isn't text. Inspect the actual line boxes, including wrapped URLs.
      const range = document.createRange();
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        if (!walker.currentNode.textContent.trim()) continue;
        range.selectNodeContents(walker.currentNode);
        if ([...range.getClientRects()].some(r => r.width && !inside(r, b)))
          errors.push(name + ' label clipped');
      }
    }
    return {
      errors,
      edges: ['[data-v=corp]', '#copyUrl'].map(s => Math.round(rect(document.querySelector(s)).right)),
      cta: [cta.scrollHeight, cta.clientHeight],
    };
  }, selectors);
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
  const failures = [];
  try {
    for (const width of [320, 360, 393, 430, 480, 481, 759, 760, 768, 1024, 1440]) {
      for (const scale of [1, 2]) {
        const p = await browser.newPage({ viewport: { width, height: 800 },
          isMobile: true, hasTouch: true, serviceWorkers: 'block' });
        p.setDefaultTimeout(4000);
        p.on('pageerror', e => failures.push([width, scale, e.message]));
        await p.route('**/*', r => r.request().url() === 'https://local.test/' ?
          r.fulfill({ path: 'index.html' }) : r.abort());
        await p.goto('https://local.test/');
        await p.evaluate(() => Object.defineProperty(navigator, 'clipboard', {
          value: { writeText: async () => { throw new Error('permission denied'); } }
        }));
        if (scale === 2) await enlarge(p);
        // Freeze the shine over the button so its bounds aren't timing-dependent.
        await p.addStyleTag({ content: '.cta::after{animation:none!important;left:30%!important}' });
        const first = await measure(p, '.brand,.links a,.cta,#kyMore,.seg button,#quickGo,#copyUrl');
        if (first.cta[0] > first.cta[1] + 1) first.errors.push('shine taller than CTA');
        console.log(width, scale, JSON.stringify(first));
        if (first.errors.length) {
          failures.push([width, scale, first.errors]);
          await p.close();
          continue;
        }
        for (let n = 0; n < 5 && !await p.locator('.cta:focus').count(); n++)
          await p.keyboard.press('Tab');
        assert.equal(await p.locator('.cta:focus').count(), 1, 'CTA reachable by Tab');
        await p.keyboard.press('Enter');
        await p.waitForFunction(() => location.hash === '#form');
        await p.tap('[data-v=corp]');
        await p.waitForSelector('#corpBox');
        await p.tap('[data-v=person]');
        await p.waitForSelector('#personBox');
        await p.fill('#birth input', '2000');
        await p.selectOption('#birth [data-bp=m]', { label: '12' });
        await p.selectOption('#birth [data-bp=d]', { label: '31' });
        await p.tap('#quickGo');
        await p.waitForSelector('#step2');
        await p.tap('[data-v=yes]');
        await p.waitForSelector('#addrTo');
        await p.tap('[data-v=no]');
        await p.waitForSelector('#addrTo', { state: 'hidden' });
        await p.tap('#copyUrl');
        await p.waitForFunction(() => document.querySelector('#copyUrl').textContent.includes('https://'));
        const next = await measure(p, '#birth input,#birth select,#destSeg button,#go,#copyUrl');
        if (next.errors.length) failures.push([width, scale, next.errors]);
        await p.close();
      }
    }
    assert.deepEqual(failures, []);
    console.log('All 22 layouts and interactions passed.');
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
