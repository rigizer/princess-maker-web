import { Color, DoubleSide, MathUtils, MeshBasicMaterial } from "three";
import { drawFace } from "./face";
import { hairMesh } from "./hairMesh";

const { lerp } = MathUtils;
// Height, width and depth of the scalp beneath the hair.
const scalp = [
  [-0.18, 0.018, 0.017],
  [-0.07, 0.47, 0.44],
  [0.3, 0.79, 0.75],
  [0.71, 0.899, 0.877],
  [1.432, 0.863, 0.81],
];

// Position a point around the head. An angle of zero faces forwards.
function around(a, y, lift, width) {
  const i = Math.max(
    0,
    Math.min(
      scalp.length - 2,
      scalp.findLastIndex((row) => row[0] <= y),
    ),
  );
  const t = (y - scalp[i][0]) / (scalp[i + 1][0] - scalp[i][0]);
  const radius = (k) => lerp(scalp[i][k], scalp[i + 1][k], t) + lift;
  return [radius(1) * Math.sin(a), y, radius(2) * Math.cos(a), width];
}

// Side-parted hair: a fringe and cheek lock on the left, one side tucked
// behind the ear on the right, and three overlapping falls down the back.
export function gothicHair(p, tools) {
  const { loft, bead, cord, add, cloth } = tools;
  const { hair, skin } = p;
  drawFace(p, tools);
  const t = p.length / 100;
  const length = 3.67 + t * 4.26;
  const { lock, finish } = hairMesh(hair, add, { flowing: true });
  const roots = new MeshBasicMaterial({
    color: new Color(hair).multiplyScalar(0.62),
    side: DoubleSide,
  });
  loft(roots, scalp, (v, a, u) => {
    v.y -= 1.26 * Math.exp(-(a ** 4) * 0.7) * u ** 5;
  });

  // Group the back into falls of different lengths, each ending in one point.
  const falls = [
    { count: 7, top: -0.66, end: -0.5, reach: 0.83, spread: 0.5, z: -0.06 },
    { count: 7, top: 0.04, end: 0.42, reach: 1, spread: 0.5, z: 0.1 },
    { count: 7, top: 0.7, end: 0.96, reach: 0.7, spread: 0.42, z: -0.12 },
  ];
  // Shorter hair needs less sway and narrower locks to keep the same outline.
  const grown = Math.min(1, 0.45 + t);
  falls.forEach(({ count, top, end, reach, spread, z }, g) => {
    for (let i = 0; i < count; i++) {
      const u = (2 * i) / (count - 1) - 1;
      const w = Math.max(-1, Math.min(1, top + u * 0.36));
      const base = Math.sqrt(1 - w * w);
      const tip =
        length * (reach + 0.24 * (1 - t) * (1 - reach) * 2) -
        0.5 * grown * Math.abs(u) ** 1.6 -
        0.1 * Math.sin(i * 2.4);
      const y = (f) => lerp(1.32, tip, f);
      const x = (f) =>
        lerp(
          w * 1.03,
          end + u * spread * (1 - 0.8 * f ** 2.4),
          Math.min(1, f * 1.5),
        ) +
        0.13 * grown * Math.sin(f * 4.4 + g * 1.9);
      lock(
        [
          [w * 0.14, -0.166, 0.032, 0.031],
          [w * 0.55, -0.05 + 0.26 * w * w, -0.66 * base - 0.04, 0.18],
          [w * 0.94, 0.674 + 0.125 * w * w, -0.93 * base - 0.13, 0.22],
          [w * 1.0, 1.32, -0.83 * base - 0.26, 0.2],
          [x(0.26), y(0.26), -0.4 * base - 0.78 + z, 0.235],
          [x(0.52), y(0.52), -1.1 + z, 0.215],
          [x(0.78), y(0.78), -1.16 + z, 0.16],
          [x(0.93), y(0.93), -1.18 + z, 0.072],
          [x(1), y(1), -1.2 + z, 0.001],
        ],
        0.84 + 0.05 * g,
        0.72,
      );
    }
  });

  // Fill the crown between the back and the two front sections.
  for (const s of [-1, 1])
    for (let i = 0; i < 5; i++) {
      const a = s * (1.05 + 0.27 * i);
      lock(
        [
          [-0.05, -0.19, 0.0, 0.02],
          around(a, -0.03, 0.03, 0.15),
          around(a, 0.3, 0.035, 0.2),
          around(a + 0.05 * s, 0.72, 0.03, 0.21),
          around(a + 0.16 * s, 1.1, 0.0, 0.15),
          around(a + 0.28 * s, 1.36, -0.05, 0.001),
        ],
        0.9,
        0.34,
      );
    }

  // Sweep from the parting across the forehead and behind the exposed ear.
  const part = -0.3;
  for (let i = 0; i < 8; i++) {
    const f = i / 5;
    const rise = 0.5 * f;
    lock(
      [
        around(part, -0.12 + 0.02 * i, 0.05, 0.012),
        around(part + 0.2, 0.19 - rise * 0.34, 0.1, 0.15),
        around(0.3, 0.47 - rise * 0.72, 0.1, 0.175),
        around(0.82, 0.72 - rise * 0.8, 0.085, 0.16),
        around(1.26, 0.93 - rise * 0.72, 0.07, 0.16),
        around(1.72, 1.13 - rise * 0.56, 0.06, 0.155),
        around(2.2, 1.48 - rise * 0.5, 0.07, 0.12),
        [0.66 - 0.1 * f, 2.05, -0.74, 0.07],
        [0.62 - 0.1 * f, 2.5, -0.86, 0.001],
      ],
      0.97 - 0.03 * (i % 2),
      0.5,
    );
  }

  // The left fringe falls in broad pieces that stop above the eye.
  for (let i = 0; i < 6; i++) {
    const f = i / 5;
    const a = lerp(-0.36, -1.62, f);
    lock(
      [
        around(part, -0.12 + 0.02 * i, 0.05, 0.012),
        around(lerp(part, a, 0.5), 0.12 + 0.03 * f, 0.1, 0.13),
        around(lerp(part, a, 0.85), 0.36 + 0.07 * f, 0.12, 0.155),
        around(a - 0.06, 0.58 + 0.12 * f, 0.12, 0.135),
        around(a - 0.19, 0.74 + 0.26 * f, 0.1, 0.07),
        around(a - 0.33, 0.85 + 0.38 * f, 0.07, 0.001),
      ],
      0.98,
      0.46,
    );
  }
  // One narrow lock interrupts the open forehead.
  lock(
    [
      around(part, -0.11, 0.07, 0.006),
      around(part + 0.05, 0.22, 0.14, 0.055),
      around(part + 0.12, 0.5, 0.14, 0.05),
      around(part + 0.05, 0.74, 0.1, 0.026),
      around(part - 0.05, 0.87, 0.07, 0.001),
    ],
    1.02,
    0.5,
  );

  // Two cheek locks: the left one continues over the shoulder.
  const fall = 2.75 + t * 1.75;
  for (let i = 0; i < 5; i++) {
    const f = i / 4;
    const end = fall + 0.3 * Math.cos(i * 2.1);
    lock(
      [
        around(part - 0.15, -0.08, 0.03, 0.01),
        around(-0.84 - 0.66 * f, 0.24, 0.1, 0.13),
        around(-0.97 - 0.67 * f, 0.74, 0.11, 0.15),
        around(-0.98 - 0.66 * f, 1.25, 0.1, 0.13),
        [-0.78 - 0.2 * f, 1.85, 0.5 - 0.38 * f, 0.135],
        [-0.98 - 0.14 * f, 2.48, 0.74 - 0.2 * f, 0.13],
        [-0.86 - 0.1 * f, lerp(2.48, end, 0.55), 0.98 - 0.16 * f, 0.1],
        [-0.96 - 0.02 * f, lerp(2.48, end, 0.86), 1.0 - 0.12 * f, 0.05],
        [-0.87, end, 1.02 - 0.1 * f, 0.001],
      ],
      1.02 - 0.03 * i,
      0.7,
    );
  }
  for (let i = 0; i < 2; i++)
    lock(
      [
        around(0.78 + 0.1 * i, 0.5, 0.06, 0.02),
        around(0.92 + 0.1 * i, 0.82, 0.08, 0.055),
        around(0.98 + 0.1 * i, 1.2, 0.06, 0.05),
        [0.74 + 0.03 * i, 1.62, 0.44, 0.042],
        [0.68 + 0.05 * i, 1.94 - 0.2 * i, 0.47, 0.018],
        [0.72 + 0.05 * i, 2.16 - 0.3 * i, 0.46, 0.001],
      ],
      1,
      0.6,
    );

  // Exposed ear and a single gold drop.
  bead(skin, 0.885, 1.27, 0.0, 0.066, 0.2, 0.125).rotation.x = 0.18;
  cord(
    cloth.metal,
    0.009,
    [0.93, 1.44, 0.03],
    [0.95, 1.56, 0.05],
    [0.95, 1.7, 0.05],
  );
  bead(cloth.metal, 0.95, 1.46, 0.04, 0.026);
  bead(cloth.metal, 0.95, 1.79, 0.05, 0.042, 0.1, 0.042);

  // One muted flower spray on the side with the fuller fringe.
  for (const [x, y, z, size] of [
    [-0.99, 0.42, 0.36, 1],
    [-1.06, 0.68, 0.22, 0.74],
  ]) {
    for (let j = 0; j < 15; j++) {
      const a = j * 2.399,
        r = 0.05 * Math.sqrt(j) * size;
      bead(
        cloth.lining,
        x - (0.1 - 0.008 * j) * size,
        y + r * Math.sin(a),
        z + r * Math.cos(a) + 0.03,
        0.05 * size,
        0.09 * size,
        0.07 * size,
      ).rotation.x = -a;
    }
    bead(cloth.metal, x - 0.15 * size, y, z + 0.03, 0.022);
  }
  finish();
}
