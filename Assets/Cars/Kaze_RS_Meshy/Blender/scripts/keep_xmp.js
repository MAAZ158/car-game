// Copies Meshy's XMP block (AIGenerated, ContentID, Provider, ...) from a source PNG into PNGs we derive from it.
// node keep_xmp.js source.png out1.png [out2.png ...]      (Meshy's terms: do not strip the AI identifiers)
const fs = require('fs'); const [, , src, ...outs] = process.argv;
const chunks = b => { const r = []; for (let i = 8; i < b.length;) { const n = b.readUInt32BE(i); r.push({ t: b.toString('latin1', i + 4, i + 8), raw: b.subarray(i, i + 12 + n) }); i += 12 + n } return r };
const isXmp = c => c.t === 'iTXt' && c.raw.includes('XML:com.adobe.xmp'); const xmp = chunks(fs.readFileSync(src)).find(isXmp);
if (!xmp) throw new Error('no XMP in ' + src);
for (const o of outs) { const b = fs.readFileSync(o), c = chunks(b).filter(c => !isXmp(c)); c.splice(1, 0, xmp);
  fs.writeFileSync(o, Buffer.concat([b.subarray(0, 8), ...c.map(c => c.raw)]));
  console.log(o.split(/[\\/]/).pop(), 'AIGenerated' , fs.readFileSync(o).includes('AIGenerated="true"')) }
