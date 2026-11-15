// Renders dist/poster.html to dist/poster.png, dist/poster.pdf and dist/preview.png
import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { preparePage } from './fonts.mjs';

const { width, height } = JSON.parse(readFileSync('build/size.json', 'utf8'));
const browser = await chromium.launch();

const page = await browser.newPage({ viewport: { width, height } });
await preparePage(page, resolve('dist/poster.html'));
await page.screenshot({ path: 'dist/poster.png' });
await page.pdf({ path: 'dist/poster.pdf', width: `${width}px`, height: `${height}px`, printBackground: true, pageRanges: '1' });

const small = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 2000 / width });
await preparePage(small, resolve('dist/poster.html'));
await small.screenshot({ path: 'dist/preview.png' });

console.log(`rendered dist/poster.png, dist/poster.pdf, dist/preview.png (${width} x ${height})`);
await browser.close();
