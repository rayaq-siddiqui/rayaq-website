// Usage: NODE_PATH=$(npm root -g) node tools/site/render_images.js
// Renders favicon.png, apple-touch-icon.png and og.png from favicon.svg and og.html.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const STATIC = path.join(__dirname, '../../frontend/static');
const icon = fs.readFileSync(path.join(STATIC, 'favicon.svg'), 'utf8');

(async () => {
  const browser = await chromium.launch();
  const shoot = async (html, width, height, name, omitBackground) => {
    const page = await browser.newPage({ viewport: { width, height } });
    await page.setContent(html);
    await page.screenshot({ path: path.join(STATIC, name), omitBackground });
    await page.close();
  };
  const iconPage = (size, background) =>
    `<style>body{margin:0;background:${background}}svg{display:block;width:${size}px;height:${size}px}</style>${icon}`;
  await shoot(iconPage(48, 'transparent'), 48, 48, 'favicon.png', true);
  await shoot(iconPage(180, '#3b6b5e'), 180, 180, 'apple-touch-icon.png', false);
  await shoot(fs.readFileSync(path.join(__dirname, 'og.html'), 'utf8'), 1200, 630, 'og.png', false);
  await browser.close();
})();
