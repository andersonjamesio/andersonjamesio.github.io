#!/usr/bin/env node
/* shots — A7 screenshot capture with true viewport emulation.
   Raw headless chromium enforces a ~500px minimum window width, which silently
   fakes the mobile shot; Playwright viewports do not. Usage:
     node system/bin/shots.js <job_dir>
   Writes 06-screenshots/{w390,w768,w1440,full}.png and reports any horizontal
   overflow it finds (document wider than viewport = instant QA fail). */
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const job = path.resolve(process.argv[2]);
  const url = 'file://' + path.join(job, '05-render', 'index.html');
  const out = path.join(job, '06-screenshots');
  require('fs').mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || '/opt/pw-browsers/chromium/chrome-linux/chrome' })
    .catch(() => chromium.launch());           // fall back to playwright's own resolution
  let overflow = [];
  for (const [w, h] of [[390, 844], [768, 1024], [1440, 900]]) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    await page.goto(url, { waitUntil: 'networkidle' });
    await page.waitForTimeout(600);            // let entrance transitions settle
    const scrollW = await page.evaluate(() => document.documentElement.scrollWidth);
    if (scrollW > w) overflow.push(`${w}px viewport: document is ${scrollW}px wide (HORIZONTAL OVERFLOW)`);
    await page.screenshot({ path: path.join(out, `w${w}.png`) });
    if (w === 1440) {
      await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); // trigger all reveals
      await page.waitForTimeout(700);
      await page.screenshot({ path: path.join(out, 'full.png'), fullPage: true });
    }
    await page.close();
  }
  await browser.close();
  if (overflow.length) { console.error('FAIL\n  ' + overflow.join('\n  ')); process.exit(2); }
  console.log('PASS — 4 screenshots, no horizontal overflow at any viewport');
})();
