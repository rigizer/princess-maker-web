import * as T from "three";
import { hairstyle } from "./hairstyle";
import { costume } from "./costume";
import { portrait } from "./face";
export function createPrincess(p) {
  const root = new T.Group();
  const { skin, hair, dress, eyes } = p,
    gold = "#ffcd83",
    black = "#24152f",
    style = p.styleId ?? 0;
  const materials = new Map();
  function add(geo, color, x = 0, y = 0, z = 0) {
    if (!materials.has(color))
      materials.set(
        color,
        new T.MeshStandardMaterial({
          ...(typeof color === "string" ? { color } : { map: color }),
          side: T.DoubleSide,
          roughness: color === gold ? 0.32 : 0.75,
        }),
      );
    const mesh = new T.Mesh(geo, materials.get(color));
    mesh.position.set(x, y, z);
    root.add(mesh);
    return mesh;
  }
  const sphere = new T.SphereGeometry(1, 28, 20);
  function bead(color, x, y, z, w, h = w, d = w) {
    const m = add(sphere, color, x, y, z);
    m.scale.set(w, h, d);
    return m;
  }
  function cord(color, r, ...points) {
    add(
      new T.TubeGeometry(
        new T.CatmullRomCurve3(points.map((a) => new T.Vector3(...a))),
        32,
        r,
        7,
        false,
      ),
      color,
    );
  }
  // Cross sections in local coordinates, sampled along the length of the garment or limb.
  function loft(color, rows, warp = () => {}) {
    const curves = Array.from({ length: 5 }, (_, i) =>
      rows.map((row) => row[i] ?? 0),
    );
    const steps = (rows.length - 1) * 5,
      geo = new T.PlaneGeometry(1, 1, 80, steps);
    const { position, uv } = geo.attributes;
    for (let j = 0; j <= steps; j++) {
      const t = (j / steps) * (rows.length - 1),
        n = Math.floor(t);
      const [y, w, d, x, z] = curves.map((a) =>
        interpolate(
          a[Math.max(0, n - 1)],
          a[n],
          a[Math.min(n + 1, a.length - 1)],
          a[Math.min(n + 2, a.length - 1)],
          t - n,
        ),
      );
      for (let i = 0; i <= 80; i++) {
        const a = (i / 80 - 0.5) * Math.PI * 2,
          v = new T.Vector3(x + w * Math.sin(a), y, z + d * Math.cos(a));
        warp(v, a, j / steps);
        position.setXYZ(j * 81 + i, v.x, v.y, v.z);
        uv.setXY(j * 81 + i, i / 80, y / 2);
      }
    }
    geo.computeVertexNormals();
    add(geo, color);
  }
  const body = 1 + p.build * 0.002 - 0.1,
    waist = (0.71 * body * p.waist) / 64,
    hip = (1.17 * body * p.hips) / 92,
    bust = p.bust / 88;
  const end = 5.2 + (p.arm / 55) * 2.15;
  const upperCovered = style === 2 || style === 5;
  loft(skin, [
    [1.64, 0.34, 0.32],
    [2.23, 0.36, 0.35],
    [2.45, 0.59, 0.42],
    [2.64, upperCovered ? 1.13 * body : 1.35 * body, 0.51],
    [2.9, upperCovered ? 1.12 * body : 1.39 * body, 0.56],
    [3.3, 1, 0.5],
  ]);
  if (style === 0 || style === 3) {
    loft(style === 3 ? dress : black, [
      [2.07, 0.357, 0.356],
      [2.23, 0.38, 0.371],
    ]);
    for (const y of [2.07, 2.22])
      loft(gold, [
        [y, 0.384, 0.376],
        [y + 0.018, 0.384, 0.376],
      ]);
    bead(gold, 0, 2.26, 0.4, 0.109, 0.145, 0.05);
    bead(eyes, 0, 2.27, 0.436, 0.077, 0.105, 0.046);
  }
  const neckline = (v, a, t) => {
    v.y +=
      (0.27 * Math.exp(-a * a * 12) - 0.17 * Math.sin(a) ** 2) * (1 - t) ** 6;
  };
  const chest = 1.14 * body * bust;
  const tools = { loft, bead, cord, gem, gold, add };
  const sizes = { body, waist, hip, chest, end };
  loft(
    dress,
    [
      [2.99, chest, 0.71, 0, 0.1],
      [3.39, chest + 0.03, 0.83, 0, 0.14],
      [3.94, 0.95 * body, 0.62],
      [4.65, waist, 0.5],
      [5, waist + 0.07, 0.54],
      [5.65, hip, 0.69],
      [6.1, hip + 0.1, 0.76],
      [7, hip, 0.78],
      [9, 1.46, 0.96],
      [11.4, 2.1, 1.3],
      [11.41, 0.01, 0.01],
    ],
    (v, a, t) => {
      if (!upperCovered) neckline(v, a, t);
      const f = 1 + Math.max(0, v.y - 6) * 0.012 * Math.cos(a * 18);
      v.x *= f;
      v.z *= f;
    },
  );
  if (!upperCovered) {
    for (const [dy, color, size] of [
      [0, style === 0 ? black : "#fff4e6", 0.087],
      [0.072, gold, 0.019],
      [0.115, gold, 0.01],
    ]) {
      const points = Array.from({ length: 65 }, (_, i) => {
        const a = (i * Math.PI) / 32;
        return [
          chest * Math.sin(a),
          2.99 +
            dy +
            0.27 * Math.exp(-12 * Math.min(a, 2 * Math.PI - a) ** 2) -
            0.17 * Math.sin(a) ** 2,
          0.12 + (0.72 + dy) * Math.cos(a),
        ];
      });
      cord(color, size, ...points);
    }
    for (let i = 0; i < 56; i++) {
      let a = (i * Math.PI) / 28;
      bead(
        gold,
        chest * Math.sin(a),
        3 +
          0.27 * Math.exp(-12 * Math.min(a, 2 * Math.PI - a) ** 2) -
          0.17 * Math.sin(a) ** 2,
        0.105 + 0.81 * Math.cos(a),
        0.024,
      );
    }
  }
  loft([black, "#1a3446", dress, "#fff1ee", "#573070", dress][style], [
    [4.33, waist + 0.11, 0.572],
    [4.75, waist + 0.05, 0.55],
    [5.12, waist + 0.2, 0.605],
  ]);
  for (const y of [4.34, 5.1])
    loft(gold, [
      [y, waist + (y < 5 ? 0.116 : 0.205), y < 5 ? 0.58 : 0.615],
      [y + 0.035, waist + (y < 5 ? 0.116 : 0.205), y < 5 ? 0.58 : 0.615],
    ]);
  function gem(x, y, z, r) {
    add(new T.OctahedronGeometry(r), gold, x, y, z).scale.y = 1.42;
    add(new T.OctahedronGeometry(0.73 * r), eyes, x, y, z + 0.34 * r).scale.y =
      1.42;
  }
  if (style !== 2 && style !== 5) gem(0, 4.75, 0.59, 0.225);
  if (style === 0 || style === 1 || style === 4) gem(0, 3.35, 1, 0.16);
  if (style !== 0) {
    hairstyle(p, tools);
    costume(p, tools, sizes);
  } else {
    const length = 3.4 + p.length * 0.04;
    loft(
      hair,
      [
        [-0.09, 0.1, 0.08, 0, -0.12],
        [0.47, 0.99, 0.8, 0, -0.23],
        [1.5, 1.07, 0.68, 0, -0.49],
        [2.5, 1.26, 0.47, 0, -0.72],
        [length * 0.85, 1.55, 0.45, 0, -0.97],
        [length, 1.48, 0.2, 0, -1.1],
      ],
      (v, a, t) => {
        v.y -= t ** 6 * (0.38 + 0.36 * Math.cos(a * 15));
        v.x += 0.07 * Math.sin(v.y * 3);
        v.z += 0.04 * Math.cos(18 * a);
      },
    );
  }
  loft(portrait(p), [
    [0.01, 0.08, 0.1],
    [0.37, 0.78, 0.77],
    [0.85, 0.921, 0.916],
    [1.31, 0.81, 0.85],
    [1.59, 0.625 + (p.face - 50) * 0.002, 0.721, 0, 0.056],
    [1.92, 0.233 + (p.face - 50) * 0.002, 0.32, 0, 0.29],
    [2, 0.03, 0.035, 0, 0.464],
  ]);
  loft(
    hair,
    [
      [-0.24, 0.01, 0.01],
      [-0.184, 0.36, 0.36],
      [0.03, 0.73, 0.73],
      [0.37, 0.97, 0.97],
      [0.73, 1.02, 1.02],
      [1.45, 1, 0.99],
    ],
    (v, a, t) => {
      v.y -= 0.91 * Math.exp(-(a ** 4) * 1.1) * t ** 6;
    },
  );
  for (const s of [-1, 1]) {
    const shoulder = s * 1.35 * body;
    loft(skin, [
      [2.58, 0.025, 0.03, shoulder * 0.92],
      [
        2.81,
        upperCovered ? 0.22 : 0.325,
        upperCovered ? 0.22 : 0.335,
        shoulder,
      ],
      [3.33, 0.3, 0.31, shoulder + s * 0.15],
      [4.94, 0.207, 0.21, shoulder + s * 0.49],
      [end, 0.143, 0.15, shoulder + s * 0.35, 0.31],
      [end + 0.29, 0.16, 0.126, shoulder + s * 0.32, 0.38],
      [end + 0.46, 0.123, 0.078, shoulder + s * 0.29, 0.45],
      [end + 0.48, 0.01, 0.016, shoulder + s * 0.29, 0.45],
    ]);
    for (let finger = 0; finger < 4; finger++) {
      const x = shoulder + s * (0.19 + finger * 0.065);
      bead(
        skin,
        x,
        end + 0.46,
        0.44,
        0.041,
        [0.145, 0.185, 0.17, 0.117][finger],
        0.054,
      ).rotation.z = s * 0.14;
    }
    bead(
      skin,
      shoulder + s * 0.18,
      end + 0.26,
      0.455,
      0.067,
      0.155,
      0.073,
    ).rotation.z = s * 0.5;
    if (style !== 0) continue;
    loft(black, [
      [3.02, 0.32, 0.34, shoulder + s * 0.12],
      [3.31, 0.41, 0.41, shoulder + s * 0.16],
      [3.65, 0.31, 0.321, shoulder + s * 0.23],
      [4.9, 0.23, 0.238, shoulder + s * 0.49],
      [end, 0.165, 0.17, shoulder + s * 0.35, 0.31],
    ]);
    for (const y of [3.09, 3.59])
      loft(gold, [
        [y, 0.36, 0.365, shoulder + s * (y < 3.2 ? 0.133 : 0.22)],
        [y + 0.035, 0.36, 0.365, shoulder + s * (y < 3.2 ? 0.133 : 0.22)],
      ]);
    cord(
      gold,
      0.015,
      [s * chest * 0.53, 3.4, 0.87],
      [s * 0.52, 3.97, 0.566],
      [s * waist * 0.56, 4.32, 0.51],
    );
    for (let i = 0; i < 3; i++)
      cord(
        gold,
        0.013,
        [0, 4.8, 0.58],
        [s * hip * 0.48, 5.25 + i * 0.112, 0.615],
        [s * hip * 0.8, 5.39 + i * 0.1, 0.449],
        [s * hip * 0.93, 5.46 + i * 0.1, 0.19],
      );
    bead(skin, s * 0.88, 1.34, 0, 0.14, 0.24, 0.14);
    for (let i = 0; i < 5; i++) {
      const x = 0.07 + i * 0.18;
      loft(hair, [
        [-0.12, 0.034, 0.04, x * 0.43 * s, 0.23],
        [0.16, 0.17, 0.12, x * 0.88 * s, 0.77 - x * x * 0.46],
        [0.47, 0.17, 0.113, (x + 0.06) * s, 0.938 - x * x * 0.64],
        [0.7 + i * 0.076, 0.122, 0.09, s * (x + 0.142), 0.95 - x * x * 0.89],
        [0.96 + i * 0.105, 0.002, 0.003, s * (x + 0.26), 0.93 - x * x * 0.94],
      ]);
    }
    for (let i = 0; i < 3; i++) {
      const x = 0.83 + i * 0.117,
        z = 0.44 - i * 0.21;
      loft(hair, [
        [0.27, 0.1, 0.09, s * 0.71, z],
        [1, 0.176, 0.19, s * x, z],
        [1.92, 0.115, 0.131, s * (x + 0.036), z + 0.12],
        [2.87, 0.104, 0.12, s * (x + 0.31), z + 0.27],
        [3.75, 0.075, 0.077, s * (x + 0.42), z + 0.34],
        [4.39 + i * 0.32, 0.003, 0.004, s * (x + 0.18), z + 0.53],
      ]);
    }
    const ex = s * 0.875;
    cord(
      gold,
      0.013,
      [s * 0.9, 0.68, 0.68],
      [s * 0.946, 1.04, 0.667],
      [ex, 1.45, 0.688],
    );
    bead(gold, ex, 1.45, 0.688, 0.054);
    cord(gold, 0.014, [ex, 1.46, 0.686], [ex, 1.78, 0.69]);
    gem(ex, 1.805, 0.69, 0.096);
    for (let i = 0; i < 6; i++)
      bead(
        dress,
        s * 0.9 + 0.14 * Math.cos(i * 1.047),
        0.62 + 0.14 * Math.sin(i * 1.047),
        0.59,
        0.126,
        0.127,
        0.096,
      );
    gem(s * 0.9, 0.62, 0.692, 0.118);
    for (let i = 0; i < 4; i++)
      bead(
        gold,
        s * (0.91 - i * 0.097),
        0.42 - i * 0.079,
        0.593 + i * 0.05,
        0.029,
      );
  }
  return root;
}
function interpolate(a, b, c, d, t) {
  return (
    b +
    0.5 *
      t *
      (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
  );
}
