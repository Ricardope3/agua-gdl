// Encuadra una foto a 1080×1920 y le pone el filtro de grano «Talavera suave».
// Uso: node grano.mjs FOTO SALIDA.jpg ZOOM X Y [1 ACERCA ACERCA]    (acercada esas veces desde ese encuadre, hacia el centro del cuadro)
//      node grano.mjs FOTO CARPETA ZOOM X Y CUADROS DE A   (la foto se acerca de DE a A veces ese encuadre: g000000.jpg, g000001.jpg…)
//      node grano.mjs CARPETA CARPETA ZOOM X Y             (los cuadros de un video, uno por uno y todos con la luz del primero)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { abreChrome } from './chrome.mjs';

const PAGINA = path.join(path.dirname(fileURLToPath(import.meta.url)), 'plantillas', 'grano.html');
const [foto, salida, zoom, x, y, cuadros = 1, de = 1, a = de] = process.argv.slice(2);
// La foto va dentro del mensaje porque WebGL no deja leer una imagen de otro archivo.
const abre = f => `data:image/${{ '.png': 'png', '.webp': 'webp' }[path.extname(f).toLowerCase()] || 'jpeg'};base64,${fs.readFileSync(f).toString('base64')}`;

async function main() {
  const video = fs.statSync(foto).isDirectory() && fs.readdirSync(foto).filter(f => f.endsWith('.jpg')).sort();
  if (video && !video.length) throw new Error(`no hay cuadros en ${foto}`);
  const nav = await abreChrome('grano', ['--enable-webgl', '--ignore-gpu-blocklist', '--use-angle=metal', '--enable-gpu']);
  await nav.va(pathToFileURL(PAGINA).href);
  const saca = async (que, archivo) => {
    const jpg = await nav.evalua(`cuadro(${JSON.stringify({ zoom: +zoom, x: +x, y: +y, ...que })})`, `no pude pintar ${path.basename(archivo)}`);
    fs.writeFileSync(archivo, Buffer.from(jpg, 'base64'));
  };
  if (video) for (const f of video) await saca({ src: abre(path.join(foto, f)), luz: 'video' }, path.join(salida, f));
  else for (let i = 0; i < +cuadros; i++) {   // la foto se manda una sola vez, con el primer cuadro
    await saca({ ...(!i && { src: abre(foto) }), acerca: +de + (a - de) * i / Math.max(1, cuadros - 1) }, cuadros > 1 ? path.join(salida, `g${String(i).padStart(6, '0')}.jpg`) : salida);
  }
  await nav.cierra();
  if (nav.errores.length) throw new Error(`errores en la página: ${nav.errores.join(' | ')}`);
  nav.limpia();
}

main().then(() => process.exit(0), e => { console.error(`grano: ${e.message}`); process.exit(1); });
