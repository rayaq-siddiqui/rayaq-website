// Usage: NODE_PATH=$(npm root -g) node tools/check_mobile.js /rml /rml/<slug> ...
// Exits non-zero when a page scrolls sideways or cuts off the site name at any width below, throws a
// script error, or, on /leetcode pages, has an SVG text label that extends past its diagram's viewBox
// (the browser clips it).
const { chromium } = require('playwright');

const WIDTHS = [320, 360, 390, 768, 1024, 1366, 1920];
const BASE = process.env.BASE_URL || 'http://localhost:8000';

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || '/opt/pw-browsers/chromium' });
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  let failed = false;
  for (const path of process.argv.slice(2)) {
    const response = await page.goto(BASE + path);
    const bad = [];
    for (const width of WIDTHS) {
      await page.setViewportSize({ width, height: 844 });
      const [scroll, cut] = await page.evaluate(() => {
        const name = document.querySelector('.topbar-brand span');
        return [document.documentElement.scrollWidth, !!name && name.scrollWidth > name.clientWidth + 1];
      });
      if (scroll > width) bad.push(`${width}px scrolls to ${scroll}`);
      if (cut) bad.push(`${width}px cuts the site name`);
    }
    const clipped = !path.startsWith('/leetcode') ? [] : await page.evaluate(() => {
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
    });
    const ok = response.status() === 200 && bad.length === 0 && clipped.length === 0;
    failed ||= !ok;
    console.log(`${ok ? 'ok      ' : 'FAIL    '}${path} status=${response.status()}${bad.length ? ' ' + bad.join(', ') : ` widths=${WIDTHS.join()}`}${clipped.length ? ' clipped=' + JSON.stringify(clipped) : ''}`);
  }
  if (errors.length) {
    failed = true;
    console.log('script errors:', errors);
  }
  await browser.close();
  process.exit(failed ? 1 : 0);
})();
