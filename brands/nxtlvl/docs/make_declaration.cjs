// Declaration for Non-Submission of Bank Statement (XtraTrust DSC issuance), A4 PDF with the company stamps placed.
// Fill the values below and re-run: node make_declaration.cjs
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const V = {
  company: 'NEXT LEVEL AI PRIVATE LIMITED',
  incDate: '',        // e.g. 05/11/2026  (from the Certificate of Incorporation)
  signatory: '',      // Director's full name
  place: '',
  date: '',
};
const blank = (v, w) => v ? `<b>${v}</b>` : `<span class="bl" style="width:${w}mm"></span>`;
const img = f => 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, '../stamp', f)).toString('base64');
const font = 'data:font/ttf;base64,' + fs.readFileSync(path.join(__dirname, '../stamp/montserrat.ttf')).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:M;font-weight:100 900;src:url(${font})}
@page{size:A4;margin:22mm 22mm 20mm}
body{font-family:Arial,Helvetica,sans-serif;font-size:11.5pt;line-height:1.65;color:#111}
.hd{text-align:center;border-bottom:2px solid #1c3aa9;padding-bottom:4mm;margin-bottom:9mm}
.hd .n{font-family:M;font-weight:800;font-size:17pt;letter-spacing:1.5px;color:#1c3aa9}
.to{margin-bottom:7mm} .sub{margin:6mm 0 7mm} p{text-align:justify;margin:0 0 5mm}
.bl{display:inline-block;border-bottom:1px solid #111;height:1.1em;vertical-align:baseline}
.sig{margin-top:9mm} .row{margin:2.2mm 0}
.stamps{display:flex;align-items:center;gap:6mm;margin:4mm 0 3mm}
.stamps .d{width:78mm} .stamps .r{width:34mm}
</style></head><body>
<div class="hd"><div class="n">${V.company}</div></div>
<div class="to">To,<br>XtraTrust DigiSign Private Limited</div>
<div class="sub">Subject :- <b>Declaration for Non-Submission of Bank Statement</b></div>
<p>Dear Sir/Madam,</p>
<p>We hereby declare that we have incorporated our Company by the name of <b>${V.company}</b> on ${blank(V.incDate, 38)}. The said document is being submitted to you. We are in the process of opening our current bank account.</p>
<p>In lieu of a bank statement or letter as required, we are providing this declaration as confirmation of our company incorporation and intent to open the Bank Account as stated above. Please consider this declaration Letter as a substitute to bank account statement/Bank Letter for XtraTrust DSC Issuance.</p>
<p>Thank You</p>
<div class="sig">
 <div class="row">Name of the Authorized Signatory : ${blank(V.signatory, 75)}</div>
 <div class="row">Company Name : <b>${V.company}</b></div>
 <div class="row" style="margin-top:5mm">Seal &amp; Sign</div>
 <div class="stamps"><img class="d" src="${img('next-level-ai-pvt-ltd_stamp_director_blue.png')}"><img class="r" src="${img('next-level-ai-pvt-ltd_stamp_round_blue.png')}"></div>
 <div class="row">Place : ${blank(V.place, 55)}</div>
 <div class="row">Date : ${blank(V.date, 55)}</div>
</div></body></html>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent(html); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, 'next-level-ai_declaration_non-submission_bank_statement.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  await b.close(); console.log('done');
})();
