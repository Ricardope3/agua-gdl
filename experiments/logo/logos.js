// Seis direcciones para el logo. Cada una se dibuja en 200 × 200 con tinta (t), fondo (f) y acento (a).
const GOTA = "M100 14C113 47 158 80 158 122A58 58 0 0 1 42 122C42 80 87 47 100 14Z";
const PETALO = "M0 -13C6 -34 31 -52 31 -80A31 31 0 0 0 -31 -80C-31 -52 -6 -34 0 -13Z";
const LOGOS = {
  azulejo: { n: "Azulejo", d: "Cuatro gotas hacen una flor de talavera.", s: (t, f, a) => `<g transform="translate(100 100) scale(.86)" fill="${t}">${[45, 135, 225, 315].map(r => `<path d="${PETALO}" transform="rotate(${r})"/>`).join("")}<circle r="11" fill="${a}"/></g>` },
  catedral: { n: "Catedral", d: "Las dos torres de la catedral de Guadalajara dentro de la gota.", s: (t, f, a) => `<path d="${GOTA}" fill="${t}"/><path d="M78 62L90 112H66ZM122 62L134 112H110Z" fill="${a}"/><path d="M62 112H94V134L100 128L106 134V112H138V120H135V156H65V120H62Z" fill="${f}"/><path d="M94 156V148A6 6 0 0 1 106 148V156Z" fill="${t}"/>` },
  papel: { n: "Papel", d: "La gota es una hoja escrita: leemos los papeles del agua.", s: (t, f) => `<path d="${GOTA}" fill="${t}"/><path d="M76 96H124M66 120H134M72 144H108" stroke="${f}" stroke-width="11" stroke-linecap="round"/>` },
  letra: { n: "La G", d: "La G de Guadalajara guarda una gota.", s: (t, f, a, k) => `<mask id="l${k}"><path d="M0 0H200V200H0Z" fill="#fff"/><path d="M100 30C110 58 144 82 144 114A44 44 0 0 1 56 114C56 82 90 58 100 30ZM112 74L200 34V98H124Z"/><path d="M100 98H200V124H100Z" fill="#fff"/></mask><circle cx="100" cy="100" r="86" fill="${t}" mask="url(#l${k})"/>` },
  vacia: { n: "Casi vacía", d: "La gota que ya casi no trae agua.", s: (t, f, a, k) => `<clipPath id="v${k}"><path d="${GOTA}"/></clipPath><path d="M30 148C54 140 76 140 100 148S146 156 170 148V190H30Z" fill="${t}" clip-path="url(#v${k})"/><path d="${GOTA}" fill="none" stroke="${t}" stroke-width="13" stroke-linejoin="round"/>` },
  llave: { n: "Llave", d: "De la llave cae una gota amarilla: el agua sucia.", s: (t, f, a) => `<path d="M22 66H42V72H72V60H64V50H72V38H48V24H116V38H92V50H100V60H92V72H112C142 72 156 90 156 116V124H120V118C120 110 116 106 108 106H42V112H22Z" fill="${t}"/><path d="M138 134C142 145 156 155 156 169A18 18 0 0 1 120 169C120 155 134 145 138 134Z" fill="${a}"/>` },
};
const C = { azul: "#1d3f9e", crema: "#fbfaf6", oro: "#f2c84b" };
let clave = 0;
const svg = (id, t = C.azul, f = C.crema, a = C.oro) => `<svg viewBox="0 0 200 200">${LOGOS[id].s(t, f, a, clave++)}</svg>`;
if (typeof module !== "undefined") module.exports = { LOGOS, C, svg };
