// Agua GDL folleto (28 Nov 2026): three icons the line set lacks, for the list of Mexican brands.
// Drawn by the rules of the kubai-icons line style (its GUIDE.md); exported as static SVG only.
import { n, P, S, D, shell, line, solid } from '../parts.mjs';

// A wave of arcs from x0 to x1 at y, each w wide and rising a (centre line), first one up:
// the same wave as glass-water's in food.mjs.
const waveLine = (x0, x1, y, count, a) => {
  const w = (x1 - x0) / count, r = (w * w / 4 + a * a) / (2 * a);
  let d = `M${n(x0)} ${n(y)}`;
  for (let i = 0; i < count; i++) d += `A${n(r)} ${n(r)} 0 0 ${i % 2 ? 0 : 1} ${n(x0 + (i + 1) * w)} ${n(y)}`;
  return d;
};

export default {
  bottle: {
    anchor: 'base',
    label: '瓶装饮料', key: 'portrait',
    ends: 'in',
    plan: '主体：瓶身（窄瓶颈、斜肩、直身，按外沿定位）；辅助：瓶盖（比瓶颈宽的实心条，画成线框会闭合，与瓶颈隔开）；细节：液面（波浪线，两端接到瓶壁，同水杯）',
    weights: { [P]: 0.65, [S]: 0.17, [D]: 0.18 },
    draw(g) {
      const { h, s } = g, x0 = 6 + h, x1 = 18 - h, nx0 = 9 + h, nx1 = 15 - h, top = 7 + h, yb = 22 - h;
      return [
        solid(g.area(8, 2, 8, 1 + s, 1), { n: 'cap', role: S }),
        shell(g.polygon([[nx0, top], [nx1, top], [nx1, 10], [x1, 12.5], [x1, yb], [x0, yb], [x0, 12.5], [nx0, 10]],
          [1.5 - h, 1.5 - h, 0, 2.5 - h, 3.5 - h, 3.5 - h, 2.5 - h, 0]), { n: 'bottle', role: P }),
        line(waveLine(x0, x1, 16, 3, 0.8), { n: 'drink', role: D, on: 'bottle' })
      ];
    },
    light: ['drink'],
    // 喝一口: the bottle tips
    fx: { t: 'keys', on: 'all', o: [12, 22], r: [-8, 2], ms: 420 },
    allow: { keyline: '瓶子本身窄，宽 12' }
  },
  'juice-box': {
    anchor: 'base',
    label: '果汁盒', key: 'portrait',
    plan: '主体：盒身（竖长，平顶）；辅助：吸管（从盒顶伸出，向右折，同汽水的吸管）；细节：盒身上的圆形标签（圆环，同牛奶）',
    weights: { [P]: 0.68, [S]: 0.13, [D]: 0.19 },
    draw(g) {
      const { h } = g;
      return [
        line(g.pl([[15, 8 + h], [15, 3 + h], [18, 3 + h]]), { n: 'straw', role: S }),
        shell(g.box(5, 8, 14, 14, [2, 2, 3.5, 3.5]), { n: 'box', role: P }),
        shell(g.ring(12, 15, 3 - Math.max(0, g.s - 2) * 0.5), { n: 'label', role: D, on: 'box' })
      ];
    },
    light: ['label'],
    // 吸一口: the straw bobs
    fx: { t: 'keys', on: ['straw'], y: [-1, 0.3], ms: 300 },
    allow: { keyline: '果汁盒本身窄，宽 14' }
  },
  candy: {
    label: '糖果', key: 'landscape', fit: 'x',
    plan: '主体：糖身（圆）；辅助：两侧拧起的糖纸（小三角，画成线框会闭合，用实心；尖伸进糖身的线里，与糖身相连）',
    weights: { [P]: 0.62, [S]: 0.38 },
    draw(g) {
      return [
        solid(g.polygon([[7.5, 12], [2, 8], [2, 16]], [0.5, 1, 1]), { n: 'left', role: S }),
        solid(g.polygon([[16.5, 12], [22, 16], [22, 8]], [0.5, 1, 1]), { n: 'right', role: S }),
        shell(g.ring(12, 12, 6), { n: 'body', role: P })
      ];
    },
    light: [], // one object: the twisted ends are the wrapper's
    // 拆糖: the candy twists one way and back
    fx: { t: 'wiggle', on: 'all', o: [12, 12], deg: 10, hz: 2.4 }
  }
};
