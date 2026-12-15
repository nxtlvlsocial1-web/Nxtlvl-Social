// Tells IndexNow which pages changed in a deploy. IndexNow is the protocol Bing and several other search engines share:
// one request, and every participating engine learns that these URLs are new or updated. Bing's index also feeds
// Copilot and ChatGPT search, so this is how a new guide gets picked up in hours instead of weeks.
//
// The key is public by design: it is the name and the content of one .txt file at the site root
// (../website/<key>.txt). The search engine fetches that file to check that the request comes from the site owner.
//
// It reads changed file names from stdin, one per line, as `git diff --name-only` prints them, keeps the pages that
// are in ../website/sitemap.xml and posts their URLs. It never fails a deploy: every problem is a warning and exit 0.
//
// Usage: git diff --name-only <before> <after> -- website | node scripts/indexnow.mjs
//        node scripts/indexnow.mjs --all      every URL in the sitemap
//        add --dry to print the request instead of sending it
import { readdirSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const flag = (name) => args.includes(name);
const dir = args.find((a) => !a.startsWith('--')) || join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'website');
const HOST = 'nxtlvlsocial.ai';
const ENDPOINTS = ['https://api.indexnow.org/indexnow', 'https://www.bing.com/indexnow'];
const warn = (msg) => { console.log(`::warning::IndexNow: ${msg}`); process.exit(0); };

// the key file: the one .txt at the site root whose content is its own name (8 to 128 letters, digits or dashes)
const key = readdirSync(dir)
  .filter((f) => /^[A-Za-z0-9-]{8,128}\.txt$/.test(f))
  .map((f) => f.slice(0, -4))
  .find((name) => readFileSync(join(dir, `${name}.txt`), 'utf8').trim() === name);
if (!key) warn('no key file in the website folder, nothing sent.');

let sitemap = '';
try { sitemap = readFileSync(join(dir, 'sitemap.xml'), 'utf8'); } catch { warn('no sitemap.xml, nothing sent.'); }
const listed = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].trim());

// website/index.html -> https://nxtlvlsocial.ai/ ; website/guides/x.html -> https://nxtlvlsocial.ai/guides/x
const toUrl = (file) => {
  const m = file.trim().replace(/\\/g, '/').match(/^(?:website\/)?(.+)\.html$/);
  if (!m) return null;
  return `https://${HOST}/${m[1] === 'index' ? '' : m[1]}`;
};

let urls;
if (flag('--all')) {
  urls = listed;
} else {
  let stdin = '';
  if (!process.stdin.isTTY) for await (const chunk of process.stdin) stdin += chunk;
  const changed = new Set(stdin.split('\n').map(toUrl).filter(Boolean));
  urls = listed.filter((u) => changed.has(u));
}
if (!urls.length) { console.log('IndexNow: no changed pages, nothing to send.'); process.exit(0); }

const body = JSON.stringify({ host: HOST, key, keyLocation: `https://${HOST}/${key}.txt`, urlList: urls });
if (flag('--dry')) { console.log(`IndexNow (dry run), ${urls.length} URL(s):\n${urls.join('\n')}`); process.exit(0); }

for (const endpoint of ENDPOINTS) {
  try {
    const res = await fetch(endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json; charset=utf-8' }, body, signal: AbortSignal.timeout(20000) });
    // 200: received. 202: received, key check pending. Both are fine.
    if (res.status === 200 || res.status === 202) { console.log(`IndexNow: ${urls.length} URL(s) sent to ${new URL(endpoint).host} (HTTP ${res.status}).`); process.exit(0); }
    console.log(`IndexNow: ${new URL(endpoint).host} answered HTTP ${res.status}.`);
    // 403 or 422: the key file is not live yet or does not match. 429: sent too often. Another endpoint will say the same.
    if ([400, 403, 422, 429].includes(res.status)) break;
  } catch (err) {
    console.log(`IndexNow: ${new URL(endpoint).host} could not be reached (${err.name}).`);
  }
}
warn('the pages were not accepted this time. The deploy itself is fine; the next deploy tries again.');
