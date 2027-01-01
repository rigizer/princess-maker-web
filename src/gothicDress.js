import { BufferAttribute, MathUtils } from "three";
import { sample } from "./atelier";
import { silhouette } from "./costume";

const tau = Math.PI * 2;
const { lerp, smoothstep } = MathUtils;

// Centre, width, starting height and depth of the large folds. Uneven values
// keep the back and the hem from repeating.
const folds = [
  [-2.86, 0.2, 5.7, 0.3],
  [-2.24, 0.16, 6.9, 0.21],
  [-1.72, 0.21, 5.9, 0.25],
  [-1.08, 0.15, 7.3, 0.2],
  [-0.62, 0.19, 6.2, 0.27],
  [-0.1, 0.13, 7.7, 0.15],
  [0.38, 0.18, 6.4, 0.24],
  [0.93, 0.2, 6.9, 0.27],
  [1.46, 0.15, 6.3, 0.19],
  [1.98, 0.22, 5.8, 0.28],
  [2.55, 0.15, 7.1, 0.2],
];

export function gothicDress(p, tools, sizes) {
  const { fabric, cord, jewel, cloth, loft } = tools;
  const { velvet, satin, lining, lace, metal } = cloth;
  const shape = silhouette(0, sizes);

  const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  function drape(a, y) {
    if (y < 5) return 0;
    let depth =
      0.011 *
      Math.sin(23 * a + 2 * Math.sin(3 * a) + 1.3 * Math.sin(7 * a)) *
      smoothstep(y, 5, 5.5) *
      (1 - smoothstep(y, 5.8, 9));
    for (const [center, width, start, amount] of folds) {
      const turn = wrap(a - center);
      depth +=
        1.5 *
        amount *
        smoothstep(y, start - 0.6, start + 5.2) *
        Math.exp(-((turn / width) ** 2));
    }
    return depth;
  }
  // The weight rests on the +x leg: that hip rises while the shoulder drops.
  function vertex(a, y, lift = 0) {
    const side = Math.sin(a);
    const lean =
      0.062 * Math.exp(-((y - 2.8) ** 2) / 0.4) -
      0.115 * Math.exp(-((y - 5.6) ** 2) / 1.5);
    const sway = 0.18 * Math.exp(-((y - 5.9) ** 2) / 3);
    const knee =
      0.13 * Math.exp(-((wrap(a + 0.55) / 0.42) ** 2) - ((y - 8.3) / 1.2) ** 2);
    const spread = lift + drape(a, y) + knee;
    return [
      sway + (shape(y, 1) + spread) * side,
      y + lean * side,
      shape(y, 3) + (shape(y, 2) + spread) * Math.cos(a),
    ];
  }
  function panel(color, left, right, top, bottom, lift, columns, rows) {
    return fabric(
      color,
      (u, v) => {
        const level = (a) => lerp(top(a), bottom(a), v);
        let a = lerp(left(4.69), right(4.69), u);
        // Two passes settle edges whose angle depends on the height.
        for (let i = 0; i < 2; i++)
          a = lerp(left(level(a)), right(level(a)), u);
        return vertex(
          a,
          level(a),
          typeof lift === "number" ? lift : lift(a, v),
        );
      },
      columns,
      rows,
    );
  }
  // Darken the space between folds, where less light reaches the cloth.
  function shadeFolds(mesh) {
    const { position } = mesh.geometry.attributes;
    const shades = new Float32Array(position.count * 3);
    for (let i = 0; i < position.count; i++) {
      const y = position.getY(i);
      const z = position.getZ(i) - shape(y, 3);
      const a = Math.atan2(position.getX(i) / shape(y, 1), z / shape(y, 2));
      const open = smoothstep(y, 5.4, 9);
      const raised = Math.min(1, drape(a, y) / 0.3);
      shades.fill(1 + open * (1.1 * raised - 0.45), i * 3, i * 3 + 3);
    }
    mesh.geometry.setAttribute("color", new BufferAttribute(shades, 3));
  }
  const back = () => -Math.PI,
    front = () => Math.PI;
  const around = (color, top, bottom, lift, rows = 8, columns = 96) =>
    panel(color, back, front, top, bottom, lift, columns, rows);
  const line = (color, width, height, lift) =>
    cord(
      color,
      width,
      ...sample(86, (u) => {
        const a = (u - 0.5) * tau;
        return vertex(a, height(a), lift);
      }),
    );
  function trim(mesh, repeats) {
    const { uv } = mesh.geometry.attributes;
    for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * repeats);
  }

  around(
    p.skin,
    () => 1.61,
    () => 3.46,
    0,
    40,
  );
  const neckline = (a) =>
    3.051 + 0.201 * Math.exp(-a * a * 12) - 0.11 * Math.sin(a) ** 2;
  around(velvet, neckline, () => 4.84, 0.014, 44);
  trim(
    around(
      lace,
      (a) => neckline(a) - 0.115,
      (a) => neckline(a) + 0.185,
      (a, v) => 0.05 + 0.03 * v + 0.012 * Math.cos(30 * a),
      8,
      240,
    ),
    26,
  );
  for (const s of [-1, 1])
    for (const a of [0.5, 1.12])
      cord(
        lining,
        0.013,
        ...sample(28, (t) =>
          vertex(
            s * (a + 0.1 * Math.sin(Math.PI * t)),
            lerp(neckline(a) + 0.15, 4.44, t),
            0.022,
          ),
        ),
      );

  const upper = (a) => 4.304 + 0.092 * Math.cos(4 * a);
  const lower = (a) => 4.987 + 0.2 * Math.exp(-4 * a * a);
  around(satin, upper, lower, 0.096, 12);
  line(metal, 0.013, upper, 0.098);
  line(metal, 0.013, lower, 0.098);
  for (const s of [-1, 1]) {
    for (const a of [0.24, 0.66, 1.3])
      cord(
        satin,
        0.016,
        ...sample(14, (t) => vertex(s * a, lerp(upper(a), lower(a), t), 0.1)),
      );
    for (let i = 0; i < 4; i++) {
      const y = 4.45 + i * 0.158;
      cord(
        lining,
        0.014,
        ...sample(12, (t) =>
          vertex(0.19 * s * (1 - 2 * t), y + 0.158 * t, 0.115),
        ),
      );
    }
  }

  // A velvet overskirt opens over the free leg to show the coloured lining.
  const opening = -0.34;
  const gap = (y) => 0.02 + 0.62 * smoothstep(y, 5, 12.4);
  const left = (y) => opening + gap(y),
    right = (y) => opening + tau - gap(y);
  // Raise the hem between folds and let the overskirt lengthen at the back.
  const floor = (a) => 11.42 + 0.3 * Math.min(0.35, drape(a, 11.4));
  const hem = (a) => floor(a) - 0.3 + 0.24 * Math.sin((a - opening) / 2) ** 2;
  shadeFolds(around(cloth.underskirt, () => 4.72, floor, 0.01, 62, 224));
  shadeFolds(
    panel(cloth.overskirt, left, right, () => 4.7, hem, 0.075, 240, 62),
  );
  for (const edge of [left, right])
    cord(
      metal,
      0.013,
      ...sample(70, (t) => {
        const y = lerp(4.95, hem(opening), t);
        return vertex(edge(y), y, 0.08);
      }),
    );
  // Close the underside so the inside of the skirt is never visible.
  fabric(
    lining,
    (u, v) => {
      const a = (u - 0.5) * tau;
      const [x, y, z] = vertex(a, floor(a), 0.01);
      return [x * (1 - v), y, z * (1 - v)];
    },
    224,
    2,
  );

  around(
    satin,
    () => 2.1,
    () => 2.2,
    0.018,
  );
  trim(
    around(
      lace,
      () => 2.15,
      () => 2.33,
      (a, v) => 0.024 + 0.015 * v,
      6,
    ),
    14,
  );
  for (const y of [2.1, 2.2]) line(metal, 0.007, () => y, 0.021);
  jewel(0, 2.29, 0.42, 0.095);
  return vertex;
}
