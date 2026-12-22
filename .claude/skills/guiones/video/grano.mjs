// Encuadra una foto a 1080×1920 y le pone el filtro de grano «Talavera suave».
// Uso: node grano.mjs FOTO SALIDA.jpg ZOOM X Y
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { abreChrome } from './chrome.mjs';

const PAGINA = path.join(path.dirname(fileURLToPath(import.meta.url)), 'plantillas', 'grano.html');
const [foto, salida, zoom, x, y] = process.argv.slice(2);

async function main() {
  const tipo = { '.png': 'png', '.webp': 'webp' }[path.extname(foto).toLowerCase()] || 'jpeg';
  // Va dentro del mensaje porque WebGL no deja leer una imagen de otro archivo.
  const src = `data:image/${tipo};base64,${fs.readFileSync(foto).toString('base64')}`;
  const nav = await abreChrome('grano', ['--enable-webgl', '--ignore-gpu-blocklist', '--use-angle=metal', '--enable-gpu']);
  await nav.va(pathToFileURL(PAGINA).href);
  await nav.evalua(`pinta(${JSON.stringify({ src, zoom: +zoom, x: +x, y: +y })})`, 'no pude pintar la foto');
  const { data } = await nav.P('Page.captureScreenshot', { fromSurface: true, captureBeyondViewport: false, format: 'jpeg', quality: 95 });
  await nav.cierra();
  if (nav.errores.length) throw new Error(`errores en la página: ${nav.errores.join(' | ')}`);
  fs.writeFileSync(salida, Buffer.from(data, 'base64'));
  nav.limpia();
}

main().then(() => process.exit(0), e => { console.error(`grano: ${e.message}`); process.exit(1); });
