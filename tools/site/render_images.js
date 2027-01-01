// Usage: NODE_PATH=$(npm root -g) node tools/site/render_images.js
// Renders chalk-icon.png, chalk-touch-icon.png and og.png from chalk-icon.svg and og.html, and one link
// preview per section, previews/<section>.png, from preview.html and the section's icon.
// Name one or more of those files to render only them.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const STATIC = path.join(__dirname, '../../frontend/static');
const only = process.argv.slice(2);
const dataUri = (name, type) => `data:${type};base64,${fs.readFileSync(path.join(STATIC, name)).toString('base64')}`;
// The words of each section's tile or panel on the homepage.
const PREVIEWS = {
  cloudmesh: ['CloudMesh', 'Train ML models on your friends’ computers'],
  rml: ['rml', 'An ML engine in C++, from scratch'],
  leetcode: ['LeetCode patterns', 'Every interview pattern'],
  'ml-models': ['ML models', 'From math to serving'],
  jj: ['jj internals', 'How Jujutsu works'],
  'jj-dojo': ['jj-dojo', 'jj inside VS Code'],
  'jj-vfs': ['jj VFS', 'A repo as a file system'],
  'jj-server': ['jj-server', 'A jj repo over gRPC'],
};
const icon = fs.readFileSync(path.join(STATIC, 'chalk-icon.svg'), 'utf8');

(async () => {
  const browser = await chromium.launch();
  const shoot = async (html, width, height, name, omitBackground) => {
    if (only.length && !only.includes(name)) return;
    const page = await browser.newPage({ viewport: { width, height } });
    await page.setContent(html);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(STATIC, name), omitBackground });
    await page.close();
  };
  const iconPage = (size, background) =>
    `<style>body{margin:0;background:${background}}svg{display:block;width:${size}px;height:${size}px}</style>${icon}`;
  await shoot(iconPage(48, 'transparent'), 48, 48, 'chalk-icon.png', true);
  await shoot(iconPage(180, '#3b6b5e'), 180, 180, 'chalk-touch-icon.png', false);
  const og = fs
    .readFileSync(path.join(__dirname, 'og.html'), 'utf8')
    .replace('AVATAR_URI', dataUri('avatar.webp', 'image/webp'))
    .replace('FONT_URI', dataUri('fonts/onest.woff2', 'font/woff2'))
    .replace('ICONS', ['rml', 'leetcode', 'ml-models', 'jj', 'jj-server'].map((name) => `<img src="${dataUri(`icons/${name}.svg`, 'image/svg+xml')}" alt="" />`).join(''));
  await shoot(og, 1200, 630, 'og.png', false);
  const preview = fs
    .readFileSync(path.join(__dirname, 'preview.html'), 'utf8')
    .replace('AVATAR_URI', dataUri('avatar.webp', 'image/webp'))
    .replace('FONT_URI', dataUri('fonts/onest.woff2', 'font/woff2'));
  for (const [section, [name, note]] of Object.entries(PREVIEWS)) {
    const card = preview
      .replace('ICON_URI', dataUri(`icons/${section}.svg`, 'image/svg+xml'))
      .replace('NAME', name)
      .replace('NOTE', note);
    await shoot(card, 1200, 630, `previews/${section}.png`, false);
  }
  await browser.close();
})();
