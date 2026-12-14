// Renders the Nxtlvl Social company stamps as transparent PNGs (blue and black ink).
// usage: node make_stamp.cjs  (edit NAME / BOTTOM / SIGN below, then re-run)
const { chromium } = require('playwright');
const path = require('path');
const NAME = 'NXTLVL SOCIAL';
const BOTTOM = 'AUTHORISED SIGNATORY';
const SIGN = 'Authorised Signatory';
const MARK = `<g transform="translate(-550 -530)">
  <path d="M713 268 Q725 353 810 365 Q725 377 713 462 Q701 377 615 365 Q701 353 713 268 Z"/>
  <path d="M295 782 L599.5 426.5 A36 36 0 0 1 650.5 477.5 Z"/>
  <path d="M350 598 L466.7 458.7 A16 16 0 0 1 489.3 481.3 Z"/>
  <path d="M450 756 L613.9 563.9 A20 20 0 0 1 642.1 592.1 Z"/></g>`;
const font = `@font-face{font-family:M;font-weight:100 900;src:url(data:font/ttf;base64,${require('fs').readFileSync(path.resolve(__dirname,'montserrat.ttf')).toString('base64')})}`;
const round = ink => `<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" viewBox="-500 -500 1000 1000" font-family="M">
  <defs><path id="top" d="M -372 0 A 372 372 0 0 1 372 0"/><path id="bot" d="M -396 0 A 396 396 0 0 0 396 0"/></defs>
  <g fill="none" stroke="${ink}"><circle r="476" stroke-width="16"/><circle r="448" stroke-width="5"/>
  <circle r="300" stroke-width="7"/><circle r="286" stroke-width="3"/></g>
  <g fill="${ink}">
   <text font-size="84" font-weight="800" letter-spacing="10" text-anchor="middle"><textPath href="#top" startOffset="50%">${NAME}</textPath></text>
   <text font-size="50" font-weight="700" letter-spacing="7" text-anchor="middle"><textPath href="#bot" startOffset="50%">${BOTTOM}</textPath></text>
   <g transform="translate(-374 0)"><path d="M0 -22 L6 -6 L22 0 L6 6 L0 22 L-6 6 L-22 0 L-6 -6Z"/></g>
   <g transform="translate(374 0)"><path d="M0 -22 L6 -6 L22 0 L6 6 L0 22 L-6 6 L-22 0 L-6 -6Z"/></g>
   <g transform="translate(0 0) scale(.62)">${MARK}</g>
  </g></svg>`;
const rect = ink => `<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="620" viewBox="0 0 1400 620" font-family="M">
  <g fill="none" stroke="${ink}"><rect x="10" y="10" width="1380" height="600" rx="34" stroke-width="12"/>
  <rect x="34" y="34" width="1332" height="552" rx="20" stroke-width="4"/></g>
  <g fill="${ink}" text-anchor="middle">
   <text x="700" y="150" font-size="60" font-weight="600" letter-spacing="2">For <tspan font-weight="800" letter-spacing="8">${NAME}</tspan></text>
   <line x1="330" y1="470" x2="1070" y2="470" stroke="${ink}" stroke-width="4" stroke-dasharray="14 10"/>
   <text x="700" y="545" font-size="52" font-weight="700" letter-spacing="3">${SIGN}</text>
  </g></svg>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2 });
  for (const [ink, tag] of [['#1c3aa9', 'blue'], ['#111111', 'black']]) {
    for (const [fn, w, h, name] of [[round, 1000, 1000, 'round'], [rect, 1400, 620, 'signatory']]) {
      await p.setViewportSize({ width: w, height: h });
      await p.setContent(`<html><head><style>${font}html,body{margin:0;background:transparent}</style></head><body>${fn(ink)}</body></html>`);
      await p.evaluate(() => document.fonts.ready);
      await p.screenshot({ path: `nxtlvl-social_stamp_${name}_${tag}.png`, omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
    }
  }
  await b.close(); console.log('done');
})();
