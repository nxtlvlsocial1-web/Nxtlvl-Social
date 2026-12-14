// Renders the Next Level AI Private Limited company stamps as transparent PNGs (blue and black ink).
// usage: node make_stamp.cjs  (edit NAME / BOTTOM / SIGN below, then re-run)
const { chromium } = require('playwright');
const path = require('path');
const NAME = 'NEXT LEVEL AI PRIVATE LIMITED';
const SLUG = 'next-level-ai-pvt-ltd';
const BOTTOM = 'AUTHORISED SIGNATORY';
const SIGNS = [['Authorised Signatory', 'signatory'], ['Director', 'director']];
const MARK = `<g transform="translate(-550 -530)">
  <path d="M713 268 Q725 353 810 365 Q725 377 713 462 Q701 377 615 365 Q701 353 713 268 Z"/>
  <path d="M295 782 L599.5 426.5 A36 36 0 0 1 650.5 477.5 Z"/>
  <path d="M350 598 L466.7 458.7 A16 16 0 0 1 489.3 481.3 Z"/>
  <path d="M450 756 L613.9 563.9 A20 20 0 0 1 642.1 592.1 Z"/></g>`;
const font = `@font-face{font-family:M;font-weight:100 900;src:url(data:font/ttf;base64,${require('fs').readFileSync(path.resolve(__dirname,'montserrat.ttf')).toString('base64')})}`;
const P = (r, d) => [r * Math.cos(d * Math.PI / 180), -r * Math.sin(d * Math.PI / 180)].map(v => v.toFixed(1)).join(' ');
const STAR = '<path d="M0 -20 L5.5 -5.5 L20 0 L5.5 5.5 L0 20 L-5.5 5.5 L-20 0 L-5.5 -5.5Z"/>';
const round = ink => `<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" viewBox="-500 -500 1000 1000" font-family="M">
  <defs><path id="top" d="M ${P(370, 211)} A 370 370 0 1 1 ${P(370, -31)}"/>
   <path id="bot" d="M ${P(398, 229)} A 398 398 0 0 0 ${P(398, 311)}"/></defs>
  <g fill="none" stroke="${ink}"><circle r="476" stroke-width="16"/><circle r="448" stroke-width="5"/>
  <circle r="300" stroke-width="7"/><circle r="286" stroke-width="3"/></g>
  <g fill="${ink}">
   <text font-size="60" font-weight="800"><textPath href="#top" textLength="1555" lengthAdjust="spacing">${NAME}</textPath></text>
   <text font-size="40" font-weight="700"><textPath href="#bot" textLength="565" lengthAdjust="spacing">${BOTTOM}</textPath></text>
   <g transform="translate(${P(374, 220).replace(' ', ' ')})">${STAR}</g>
   <g transform="translate(${P(374, 320)})">${STAR}</g>
   <g transform="scale(.62)">${MARK}</g>
  </g></svg>`;
const rect = (ink, sign) => `<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="620" viewBox="0 0 1600 620" font-family="M">
  <g fill="none" stroke="${ink}"><rect x="10" y="10" width="1580" height="600" rx="34" stroke-width="12"/>
  <rect x="34" y="34" width="1532" height="552" rx="20" stroke-width="4"/></g>
  <g fill="${ink}" text-anchor="middle">
   <text x="800" y="148" font-size="54" font-weight="600" letter-spacing="1">For <tspan font-weight="800" letter-spacing="4">${NAME}</tspan></text>
   <line x1="400" y1="470" x2="1200" y2="470" stroke="${ink}" stroke-width="4" stroke-dasharray="14 10"/>
   <text x="800" y="545" font-size="52" font-weight="700" letter-spacing="3">${sign}</text>
  </g></svg>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2 });
  for (const [ink, tag] of [['#1c3aa9', 'blue'], ['#111111', 'black']]) {
    const jobs = [[round(ink), 1000, 1000, 'round'], ...SIGNS.map(([t, n]) => [rect(ink, t), 1600, 620, n])];
    for (const [svg, w, h, name] of jobs) {
      await p.setViewportSize({ width: w, height: h });
      await p.setContent(`<html><head><style>${font}html,body{margin:0;background:transparent}</style></head><body>${svg}</body></html>`);
      await p.evaluate(() => document.fonts.ready);
      await p.screenshot({ path: `${SLUG}_stamp_${name}_${tag}.png`, omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
    }
  }
  await b.close(); console.log('done');
})();
