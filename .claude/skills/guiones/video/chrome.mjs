// Chrome sin ventana, manejado por su puerto de depuración. Lo usan capturar.mjs y agua.mjs.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ESPERA_MS = 60000;

const duerme = ms => new Promise(r => setTimeout(r, ms));

export function excepcion(r) {
  const d = r.exceptionDetails;
  return d ? (d.exception && d.exception.description) || d.text || 'error' : null;
}

class CDP {
  constructor(url) {
    this.url = url;
    this.n = 0;
    this.esperas = new Map();
    this.oyentes = [];
  }
  abre() {
    return new Promise((ok, mal) => {
      const ws = new WebSocket(this.url);
      this.ws = ws;
      ws.onopen = () => ok();
      ws.onerror = () => mal(new Error('no pude conectar con Chrome'));
      ws.onclose = () => {
        for (const [, e] of this.esperas) { clearTimeout(e.reloj); e.mal(new Error('Chrome cerró la conexión')); }
        this.esperas.clear();
      };
      ws.onmessage = ev => this.recibe(JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString('utf8')));
    });
  }
  recibe(m) {
    if (m.id !== undefined) {
      const e = this.esperas.get(m.id);
      if (!e) return;
      this.esperas.delete(m.id);
      clearTimeout(e.reloj);
      if (m.error) e.mal(new Error(`${e.metodo}: ${m.error.message}`));
      else e.ok(m.result);
      return;
    }
    for (const f of this.oyentes) f(m);
  }
  manda(metodo, params = {}, sesion) {
    const id = ++this.n;
    const msg = { id, method: metodo, params };
    if (sesion) msg.sessionId = sesion;
    return new Promise((ok, mal) => {
      const reloj = setTimeout(() => {
        this.esperas.delete(id);
        mal(new Error(`${metodo}: Chrome no respondió en ${ESPERA_MS / 1000} s`));
      }, ESPERA_MS);
      this.esperas.set(id, { ok, mal, metodo, reloj });
      this.ws.send(JSON.stringify(msg));
    });
  }
  evento(nombre, sesion) {
    return new Promise((ok, mal) => {
      const reloj = setTimeout(() => mal(new Error(`${nombre}: no llegó`)), ESPERA_MS);
      const f = m => {
        if (m.method === nombre && m.sessionId === sesion) {
          clearTimeout(reloj);
          this.oyentes = this.oyentes.filter(x => x !== f);
          ok(m.params);
        }
      };
      this.oyentes.push(f);
    });
  }
}

// quien: el nombre del programa, para sus mensajes de error. extra: más opciones de Chrome.
export async function abreChrome(quien, extra = []) {
  if (typeof WebSocket === 'undefined') {
    console.error(`${quien}: hace falta Node 22 o más nuevo (este es ${process.version})`);
    process.exit(2);
  }
  if (!fs.existsSync(CHROME)) {
    console.error(`${quien}: no encuentro Chrome en ${CHROME} (o pon su ruta en la variable CHROME)`);
    process.exit(2);
  }
  let errChrome = '';
  let perfil = fs.mkdtempSync(path.join(os.tmpdir(), 'capturar-'));
  const chrome = spawn(CHROME, [
    '--headless=new', '--remote-debugging-port=0', `--user-data-dir=${perfil}`, '--hide-scrollbars',
    '--force-color-profile=srgb', '--no-first-run', '--no-default-browser-check', '--disable-extensions',
    '--mute-audio', '--disable-background-networking', ...extra, 'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe'] });
  chrome.stderr.on('data', d => { errChrome = (errChrome + d).slice(-4000); });
  chrome.on('error', e => { errChrome += String(e); });

  const limpia = () => {
    if (chrome.exitCode === null && chrome.signalCode === null) { try { chrome.kill('SIGKILL'); } catch {} }
    if (perfil) { try { fs.rmSync(perfil, { recursive: true, force: true }); } catch {} perfil = null; }
  };
  process.on('exit', limpia);
  for (const s of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(s, () => { limpia(); process.exit(130); });

  const archivo = path.join(perfil, 'DevToolsActivePort');
  let url = null;
  for (const hasta = Date.now() + ESPERA_MS; !url && Date.now() < hasta;) {
    if (chrome.exitCode !== null) throw new Error(`Chrome se cerró al arrancar: ${errChrome.trim().split('\n').slice(-5).join(' | ')}`);
    try {
      const [p, ruta] = fs.readFileSync(archivo, 'utf8').split('\n');
      if (p && ruta) url = `ws://127.0.0.1:${p.trim()}${ruta.trim()}`;
    } catch {}
    if (!url) await duerme(50);
  }
  if (!url) throw new Error(`Chrome no abrió su puerto de depuración en ${ESPERA_MS / 1000} s`);

  const cdp = new CDP(url);
  await cdp.abre();
  const { targetId } = await cdp.manda('Target.createTarget', { url: 'about:blank' });
  const { sessionId: s } = await cdp.manda('Target.attachToTarget', { targetId, flatten: true });
  const P = (m, p) => cdp.manda(m, p, s);
  const errores = [];
  const avisos = [];
  cdp.oyentes.push(m => {
    if (m.sessionId !== s) return;
    if (m.method === 'Runtime.exceptionThrown') errores.push(excepcion(m.params) || 'error en la página');
    if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) {
      avisos.push(m.params.args.map(a => a.value ?? a.description ?? '').join(' '));
    }
  });
  await P('Page.enable');
  await P('Runtime.enable');
  await P('Emulation.setDeviceMetricsOverride', { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
  return {
    P, errores, avisos, limpia,
    async va(direccion) {
      const cargada = cdp.evento('Page.loadEventFired', s);
      await P('Page.navigate', { url: direccion });
      await cargada;
    },
    // Corre una expresión en la página y devuelve su valor; `que` nombra el paso si falla.
    async evalua(expression, que) {
      const r = await P('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
      const f = excepcion(r);
      if (f) throw new Error(`${que}: ${f}`);
      return r.result.value;
    },
    async cierra() { try { await cdp.manda('Browser.close'); } catch {} },
  };
}
