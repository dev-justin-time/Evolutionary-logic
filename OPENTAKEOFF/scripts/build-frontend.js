const fs = require('fs');
const path = require('path');
const { minify } = require('terser');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.join(ROOT, 'frontend');
const OUT = path.join(ROOT, 'frontend', 'dist');

async function main() {
  if (!fs.existsSync(OUT)) fs.mkdirSync(OUT, { recursive: true });
  const files = fs.readdirSync(SRC).filter(f => f.endsWith('.js'));
  for (const f of files) {
    const code = fs.readFileSync(path.join(SRC, f), 'utf8');
    const res = await minify(code, { compress: true, mangle: true });
    fs.writeFileSync(path.join(OUT, f), res.code || code);
    console.log('minified', f);
  }
  // copy pages and ot-core/api are at root frontend; also copy pages
  const pagesDir = path.join(SRC, 'pages');
  const outPages = path.join(OUT, 'pages');
  if (!fs.existsSync(outPages)) fs.mkdirSync(outPages, { recursive: true });
  for (const f of fs.readdirSync(pagesDir)) {
    fs.copyFileSync(path.join(pagesDir, f), path.join(outPages, f));
  }
  console.log('copied pages');
}

main().catch(e => { console.error(e); process.exit(1); });