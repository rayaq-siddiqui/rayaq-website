// Usage: NODE_PATH=$(npm root -g) node tools/check_mobile.js [/rml /rml/<slug> ...]
// With no paths, it checks every page in the sitemap; CI does that on every push.
// Exits non-zero when a page doesn't answer 200, scrolls sideways or cuts off the site name at any width
// below, logs a browser error (a script error, a missing file, or something the Content-Security-Policy
// blocked), or, on /leetcode pages, has an SVG text label that extends past its diagram's viewBox (the
// browser clips it).
const { chromium } = require('playwright');

const WIDTHS = [320, 360, 390, 768, 1024, 1366, 1920];
const TABS = 4;
const BASE = process.env.BASE_URL || 'http://localhost:8000';

async function everyPage() {
  const sitemap = await (await fetch(BASE + '/sitemap.xml')).text();
  const paths = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map(match => new URL(match[1]).pathname);
  if (!paths.length) throw new Error('the sitemap is empty');
  return [...new Set([...paths, '/blog', '/search?q=jj'])];
}

function clippedLabels() {
  const out = [];
  for (const svg of document.querySelectorAll('svg')) {
    const vb = svg.viewBox.baseVal;
    if (!vb || !vb.width) continue;
    for (const text of svg.querySelectorAll('text')) {
      const b = text.getBBox();
      if (b.x < vb.x - 0.5 || b.y < vb.y - 0.5 || b.x + b.width > vb.x + vb.width + 0.5 || b.y + b.height > vb.y + vb.height + 0.5) {
        out.push(text.textContent.trim());
      }
    }
  }
  return out;
}

async function check(page, path) {
  const bad = [];
  const onError = error => bad.push(`script error: ${error.message}`);
  const onConsole = message => message.type() === 'error' && bad.push(`browser error: ${message.text()}`);
  page.on('pageerror', onError);
  page.on('console', onConsole);
  try {
    const response = await page.goto(BASE + path);
    if (response.status() !== 200) bad.push(`status ${response.status()}`);
    for (const width of WIDTHS) {
      await page.setViewportSize({ width, height: 844 });
      const [scroll, cut] = await page.evaluate(() => {
        const name = document.querySelector('.topbar-brand span');
        return [document.documentElement.scrollWidth, !!name && name.scrollWidth > name.clientWidth + 1];
      });
      if (scroll > width) bad.push(`${width}px scrolls to ${scroll}`);
      if (cut) bad.push(`${width}px cuts the site name`);
    }
    if (path.startsWith('/leetcode')) {
      const clipped = await page.evaluate(clippedLabels);
      if (clipped.length) bad.push(`clipped labels ${JSON.stringify(clipped)}`);
    }
  } catch (error) {
    bad.push(error.message);
  }
  page.off('pageerror', onError);
  page.off('console', onConsole);
  return bad;
}

(async () => {
  const paths = process.argv.length > 2 ? process.argv.slice(2) : await everyPage();
  const total = paths.length;
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || '/opt/pw-browsers/chromium' });
  let failed = 0;
  await Promise.all(Array.from({ length: Math.min(TABS, total) }, async () => {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
    for (let path = paths.shift(); path; path = paths.shift()) {
      const bad = await check(page, path);
      if (bad.length) failed += 1;
      console.log(`${bad.length ? 'FAIL    ' : 'ok      '}${path}${bad.length ? ' ' + bad.join(', ') : ''}`);
    }
  }));
  await browser.close();
  console.log(`${total - failed} of ${total} pages passed at ${WIDTHS.join(', ')}px`);
  process.exit(failed ? 1 : 0);
})().catch(error => {
  console.error(error);
  process.exit(1);
});
