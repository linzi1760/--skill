#!/usr/bin/env node
/**
 * Optional runtime UI-copy snapshot. Requires the project's existing Playwright install.
 * Captures visible DOM text plus accessibility-relevant text attributes for one route/state.
 * It does not crawl all routes or prove that copy is necessary.
 */
import fs from 'node:fs/promises';
import crypto from 'node:crypto';
import { chromium } from 'playwright';

const url = process.argv[2];
const output = process.argv[3] || 'ui-copy-snapshot.json';
if (!url) {
  console.error('Usage: node scripts/capture_ui_copy.mjs <url> [output.json]');
  process.exit(2);
}
const viewport = {
  width: Number(process.env.UI_VIEWPORT_WIDTH || 1440),
  height: Number(process.env.UI_VIEWPORT_HEIGHT || 900),
};
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport });
  await page.goto(url, { waitUntil: 'networkidle' });
  const payload = await page.evaluate(() => {
    const visible = (el) => {
      const style = getComputedStyle(el);
      return style.display !== 'none' && style.visibility !== 'hidden' && el.getClientRects().length > 0;
    };
    const nodes = [...document.querySelectorAll('body *')].filter(visible);
    const text = nodes
      .filter(el => el.children.length === 0)
      .map(el => (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim())
      .filter(Boolean);
    const attrs = [];
    for (const el of nodes) {
      for (const name of ['aria-label', 'aria-description', 'title', 'placeholder', 'alt']) {
        const value = (el.getAttribute(name) || '').replace(/\s+/g, ' ').trim();
        if (value) attrs.push({ name, value, tag: el.tagName.toLowerCase(), role: el.getAttribute('role') || '' });
      }
    }
    return {
      url: location.href,
      title: document.title,
      viewport: { width: innerWidth, height: innerHeight, devicePixelRatio },
      visibleText: [...new Set(text)].sort(),
      visibleTextCounts: text.reduce((acc, value) => { acc[value] = (acc[value] || 0) + 1; return acc; }, {}),
      accessibleText: attrs,
    };
  });
  const stable = JSON.stringify(payload, null, 2);
  const result = {
    ...payload,
    sha256: crypto.createHash('sha256').update(stable).digest('hex'),
  };
  await fs.writeFile(output, JSON.stringify(result, null, 2) + '\n', 'utf8');
  console.log(`Saved ${output}; visible strings=${result.visibleText.length}; accessible attributes=${result.accessibleText.length}; sha256=${result.sha256}`);
} finally {
  await browser.close();
}
