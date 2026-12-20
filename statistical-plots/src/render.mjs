// Renders dist/statistical-plots-24x36.html to PDF, PNG (150 dpi) and dist/preview.png (2000 px wide).
// Set CHROME_PATH to use an installed Chrome instead of Playwright's bundled Chromium.
import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { width, height } = JSON.parse(readFileSync('build/size.json', 'utf8'));
const url = pathToFileURL(resolve('dist/statistical-plots-24x36.html')).href;
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});

async function open(scale) {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale });
  await page.goto(url, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  return page;
}

const print = await open(1);
await print.pdf({ path: 'dist/statistical-plots-24x36.pdf', width: `${width}px`, height: `${height}px`, printBackground: true, pageRanges: '1' });

const big = await open(150 / 96);
await big.screenshot({ path: 'dist/statistical-plots-24x36.png' });

const small = await open(2000 / width);
await small.screenshot({ path: 'dist/preview.png' });

console.log(`rendered PDF, PNG and preview (${width} x ${height} px, 24 x 36 in)`);
await browser.close();
