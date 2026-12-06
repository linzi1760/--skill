#!/usr/bin/env node
/** Capture a real browser screenshot and visible/accessibility text for a UI review baseline. */
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { chromium } from 'playwright';

const [url, outputDir = 'artifacts/ui-review', widthArg = '1440', heightArg = '900'] = process.argv.slice(2);
if (!url) {
  console.error('Usage: node scripts/capture_ui_review.mjs <url> [output-dir] [width] [height]');
  process.exit(2);
}
const width = Number(widthArg), height = Number(heightArg);
if (!Number.isInteger(width) || !Number.isInteger(height) || width < 320 || height < 320) {
  console.error('Viewport width/height must be integers >= 320.'); process.exit(2);
}
await fs.mkdir(outputDir, { recursive: true });
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  await page.goto(url, { waitUntil: 'networkidle' });
  const imagePath = path.join(outputDir, 'screen.png');
  await page.screenshot({ path: imagePath, fullPage: true });
  const payload = await page.evaluate(() => {
    const visible = el => { const s=getComputedStyle(el); return s.display!=='none' && s.visibility!=='hidden' && el.getClientRects().length>0; };
    const nodes=[...document.querySelectorAll('body *')].filter(visible);
    const visibleText=nodes.filter(el=>el.children.length===0).map(el=>(el.innerText||el.textContent||'').replace(/\s+/g,' ').trim()).filter(Boolean);
    const accessibleText=[];
    for(const el of nodes) for(const name of ['aria-label','aria-description','title','placeholder','alt']) { const value=(el.getAttribute(name)||'').trim(); if(value) accessibleText.push({name,value,tag:el.tagName.toLowerCase(),role:el.getAttribute('role')||''}); }
    return {url:location.href,title:document.title,viewport:{width:innerWidth,height:innerHeight,devicePixelRatio},visibleText,accessibleText};
  });
  const image=await fs.readFile(imagePath);
  const manifest={...payload,screenshot:imagePath,sha256:crypto.createHash('sha256').update(image).digest('hex')};
  await fs.writeFile(path.join(outputDir,'review.json'),JSON.stringify(manifest,null,2)+'\n','utf8');
  console.log(`Captured ${imagePath}; viewport=${width}x${height}; sha256=${manifest.sha256}`);
} finally { await browser.close(); }
