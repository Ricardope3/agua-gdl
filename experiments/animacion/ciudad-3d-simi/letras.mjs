// node letras.mjs [CARPETA] : dibuja los letreros en una página en blanco y los deja en CARPETA/letras.mov (ProRes 4444, con transparencia), del largo del video
import { spawn } from "node:child_process"; import { mkdtempSync, existsSync, rmSync } from "node:fs"; import { tmpdir } from "node:os"; import { join } from "node:path"; import http from "node:http";
const dir = process.argv[2] || process.env.HOME + "/Movies/agua-gdl/ciudad-3d-video", W = 1920, H = 1080, N = 7500, z = (ms) => new Promise((r) => setTimeout(r, ms));
// [entra, sale] en compases; t: el texto; k: tamaño en px; y: su línea base, de 0 a 1
const LETRAS = [
  { de: 0.12, a: 1.96, t: "El Simi baila por la ciudad", k: 92, y: .925 },
  { de: 2.75, a: 4.0, t: "Guadalajara en 3D", k: 150, y: .915 },
  { de: 4.12, a: 4.97, t: "Centro de Guadalajara", k: 92, y: .925 },
  { de: 5.08, a: 5.97, t: "Tejuino frente a la Catedral", k: 92, y: .925 },
  { de: 6.08, a: 6.97, t: "Jarabe tapatío", k: 92, y: .925 },
  { de: 7.08, a: 8.96, t: "Tlaquepaque", k: 92, y: .925 },
  { de: 9.08, a: 9.97, t: "Arcos de Zapopan", k: 92, y: .925 },
  { de: 10.08, a: 10.97, t: "Centro Zapopan", k: 92, y: .925 },
  { de: 11.08, a: 12.96, t: "Plaza de las Américas", k: 92, y: .925 },
  { de: 14.08, a: 15.96, t: "Campos de agave", k: 92, y: .925 },
  { de: 16.08, a: 16.97, t: "ITESO", k: 92, y: .925 },
  { de: 17.08, a: 17.97, t: "Tec de Monterrey", k: 92, y: .925 },
  { de: 18.08, a: 18.97, t: "Universidad Panamericana", k: 92, y: .925 },
  { de: 19.08, a: 20.97, t: "Templos del centro", k: 92, y: .925 },
  { de: 22.08, a: 22.97, t: "Mercado San Juan de Dios", k: 92, y: .925 },
  { de: 23.08, a: 23.97, t: "Mariachis", k: 92, y: .925 },
  { de: 24.08, a: 24.97, t: "Escaramuza charra", k: 92, y: .925 },
  { de: 25.08, a: 25.97, t: "Tastoanes de Tonalá", k: 92, y: .925 },
  { de: 26.08, a: 26.97, t: "Danzantes en Zapopan", k: 92, y: .925 },
  { de: 27.08, a: 27.97, t: "Afición de las Chivas", k: 92, y: .925 },
  { de: 28.08, a: 28.97, t: "Rectoría de la UdG", k: 92, y: .925 },
  { de: 29.08, a: 29.97, t: "MUSA, antigua Rectoría", k: 92, y: .925 },
  { de: 30.08, a: 32.96, t: "Templo Expiatorio", k: 92, y: .925 },
  { de: 33.08, a: 34.96, t: "Casonas como las de antes", k: 92, y: .925 },
  { de: 35.1, a: 36.96, t: "Avenida Vallarta", k: 92, y: .925 },
  { de: 37.1, a: 39.96, t: "Avenida Chapultepec", k: 92, y: .925 },
  { de: 40.12, a: 42.96, t: "El Expiatorio, de noche", k: 92, y: .925 },
  { de: 43.08, a: 44.97, t: "Navidad en el centro", k: 92, y: .925 },
  { de: 48.12, a: 99.0, t: "Guadalajara en 3D", k: 170, y: .53, fin: 1 },
  { de: 48.35, a: 99.0, t: "aguagdl.com/guadalajara-3d", k: 74, y: .64, fin: 1, peso: 500 },
  { de: 48.5, a: 99.0, t: "Mapa: © OpenStreetMap, Overture Maps, Google, Microsoft, INEGI, Setran, Meta y WRI", k: 25, y: .925, fin: 1, peso: 400 },
  { de: 48.5, a: 99.0, t: "Música: «Jarabe Tapatío», un mariachi en la calle, grabado por Lenguaverde (freesound.org), CC0", k: 25, y: .957, fin: 1, peso: 400 },
];
const PAGINA = `(() => { const L = ${JSON.stringify(LETRAS)}, W = ${W}, H = ${H}, c = document.createElement("canvas"); c.width = W; c.height = H; const x = c.getContext("2d", { willReadFrequently: true }), lim = (t) => Math.min(1, Math.max(0, t)), sale = (t) => 1 - (1 - t) ** 3;
  const uno = (l, f) => { const a = l.de * 150, b = l.a * 150, q = f - a, fuera = lim((f - (b - 9)) / 9); if (q < 0 || f >= b) return; const vel = lim(q / 12) * (1 - fuera);
    if (!l.fin) { const g = x.createLinearGradient(0, H * .70, 0, H); g.addColorStop(0, "rgba(14,12,24,0)"); g.addColorStop(.55, "rgba(14,12,24,.42)"); g.addColorStop(1, "rgba(14,12,24,.72)"); x.globalAlpha = vel; x.fillStyle = g; x.fillRect(0, H * .70, W, H * .30); }
    x.font = (l.peso || 650) + " " + l.k + "px system-ui, -apple-system, sans-serif"; x.letterSpacing = l.k > 60 ? (-l.k * .018) + "px" : "0px"; x.textBaseline = "alphabetic"; x.fillStyle = "#fff"; const P = l.t.split(" "), e = x.measureText(" ").width, an = P.map((p) => x.measureText(p).width); let u = (W - an.reduce((s, v) => s + v, 0) - e * (P.length - 1)) / 2;
    P.forEach((p, i) => { const t = lim((q - (l.k > 60 ? i * 3 : 0)) / 15), s = sale(t); x.save(); x.globalAlpha = lim(t * 1.6) * (1 - fuera); x.filter = t < 1 && l.k > 60 ? "blur(" + ((1 - s) * 7).toFixed(2) + "px)" : "none"; x.shadowColor = "rgba(10,8,20,.55)"; x.shadowBlur = l.k * .22; x.shadowOffsetY = l.k * .03; x.fillText(p, u, H * l.y + (1 - s) * l.k * .42); x.restore(); u += an[i] + e; }); };
  const cuadro = (f) => { x.globalAlpha = 1; x.clearRect(0, 0, W, H); const v = lim((f - 47.95 * 150) / 70); if (v > 0) { const g = x.createRadialGradient(W / 2, H * .52, 80, W / 2, H * .52, W * .62); g.addColorStop(0, "rgba(14,12,28,.66)"); g.addColorStop(1, "rgba(14,12,28,.34)"); x.globalAlpha = v; x.fillStyle = g; x.fillRect(0, 0, W, H); } for (const l of L) { x.globalAlpha = 1; uno(l, f); } };
  window.graba = async (a, b, u) => { let va; for (let f = a; f < b; f++) { cuadro(f); const d = x.getImageData(0, 0, W, H).data; await va; va = fetch(u, { method: "POST", body: d }); } await va; return 1; }; return document.fonts.ready.then(() => 1); })()`;
const APP = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", perfil = mkdtempSync(join(tmpdir(), "video3d-")), c = spawn(APP, ["--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + perfil, "--no-first-run", "--disable-web-security", "--force-device-scale-factor=1", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const cierra = () => { c.kill(); }; for (const k of ["SIGALRM", "SIGTERM", "SIGINT"]) process.on(k, () => { cierra(); process.exit(1); });
const base = await new Promise((r) => { let t = ""; c.stderr.on("data", (d) => { t += d; const m = t.match(/ws:\/\/([^/]+)\//); if (m) r("http://" + m[1]); }); });
const T = (await (await fetch(base + "/json")).json()).find((t) => t.type === "page"), ws = new WebSocket(T.webSocketDebuggerUrl); await new Promise((r) => { ws.onopen = r; }); let n = 0; const m = new Map(); ws.onmessage = (e) => { const d = JSON.parse(e.data); m.get(d.id)?.(d); };
const ev = (x) => new Promise((r, no) => { const id = ++n; m.set(id, (d) => d.result?.exceptionDetails || d.error ? no(new Error(JSON.stringify(d).slice(0, 600))) : r(d.result.result.value)); ws.send(JSON.stringify({ id, method: "Runtime.evaluate", params: { expression: x, awaitPromise: true, returnByValue: true } })); });
const g = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", "60", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "prores_ks", "-profile:v", "4", "-pix_fmt", "yuva444p10le", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", dir + "/letras.mov"], { stdio: ["pipe", "inherit", "inherit"] }), fin = new Promise((r) => g.on("close", r)); let k = 0;
const s = http.createServer((q, r) => { if (q.method === "OPTIONS") { r.writeHead(204, { "access-control-allow-origin": "*", "access-control-allow-headers": "*" }); return r.end(); } const b = []; q.on("data", (d) => b.push(d)); q.on("end", () => { k++; g.stdin.write(Buffer.concat(b), () => { r.writeHead(204, { "access-control-allow-origin": "*" }); r.end(); }); }); }); await new Promise((r) => s.listen(0, "127.0.0.1", r));
await ev(PAGINA); for (let i = 0; i < N; i += 150) await ev(`graba(${i},${Math.min(N, i + 150)},"http://127.0.0.1:${s.address().port}/")`);
g.stdin.end(); const q = await fin; cierra(); console.log(k, "cuadros de", N, "ffmpeg", q); process.exit(q || k !== N ? 1 : 0);
