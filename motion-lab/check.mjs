// Lists every pinned library with its installed version, then loads the ones that run without a browser.
import { readFileSync } from 'node:fs';
const pkg = JSON.parse(readFileSync(new URL('./package.json', import.meta.url)));
let bad = 0;
for (const name of Object.keys(pkg.dependencies)) {
  try {
    const v = JSON.parse(readFileSync(new URL(`./node_modules/${name}/package.json`, import.meta.url))).version;
    console.log(`ok   ${name} ${v}`);
  } catch { bad++; console.log(`MISSING ${name} (run npm ci)`); }
}
for (const name of ['three', 'gifenc', 'ola', '@dimforge/rapier3d-compat']) {
  try { await import(name); console.log(`load ${name}`); } catch (e) { bad++; console.log(`FAILED to load ${name}: ${e.message}`); }
}
process.exit(bad ? 1 : 0);
