// Local @font-face rules from the @fontsource packages, so measuring and rendering
// work offline and match the Google Fonts the poster links to.
import { createRequire } from 'node:module';
import { dirname } from 'node:path';
const require = createRequire(import.meta.url);
const pkg = (name) => dirname(require.resolve(`@fontsource/${name}/package.json`));
const faces = [
  ['Inter', 'inter', [400, 600, 700]],
  ['Space Grotesk', 'space-grotesk', [400, 500, 700]],
  ['IBM Plex Mono', 'ibm-plex-mono', [400, 600]],
];
export const fontCSS = faces.flatMap(([family, name, weights]) => weights.map((w) =>
  `@font-face{font-family:'${family}';font-weight:${w};font-style:normal;` +
  `src:url(file://${pkg(name)}/files/${name}-latin-${w}-normal.woff2) format('woff2')}`)).join('\n');

export async function preparePage(page, file) {
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await page.goto('file://' + file);
  await page.addStyleTag({ content: fontCSS });
  // load every face explicitly: document.fonts.ready alone can resolve before lazy loads start
  await page.evaluate(async () => { await Promise.all([...document.fonts].map((f) => f.load())); await document.fonts.ready; });
}
