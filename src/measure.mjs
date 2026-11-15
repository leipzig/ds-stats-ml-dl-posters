// Measures the rendered height of every card in build/measure.html -> build/heights.json
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { preparePage } from './fonts.mjs';

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 5600, height: 2000 } });
await preparePage(page, resolve('build/measure.html'));
const heights = await page.evaluate(() => {
  const out = {};
  for (const el of document.querySelectorAll('[data-mid]')) {
    el.style.position = 'relative'; el.style.left = '0'; el.style.top = '0';
    out[el.dataset.mid] = Math.ceil(el.getBoundingClientRect().height);
  }
  return out;
});
writeFileSync('build/heights.json', JSON.stringify(heights, null, 1));
console.log(`measured ${Object.keys(heights).length} cards`);
await browser.close();
