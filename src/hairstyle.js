// Styles share a scalp and face. Hair lengths are normalized to each cut.
export function hairstyle(p, tools) {
  const { loft, bead, cord, gem, gold } = tools;
  const { hair, skin, styleId: style, dress } = p;
  const t = p.length / 100;
  const bob = style === 2,
    twins = style === 3,
    princess = style === 4,
    miko = style === 5;
  const short = bob || twins;
  const length = short ? 1.78 + t * 1.48 : 3.66 + 4.5 * t;
  const pearl = "#fff6e4";
  loft(
    hair,
    [
      [-0.1, 0.04, 0.05, 0, -0.12],
      [0.4, 0.92, 0.79, 0, -0.24],
      [1.1, 1.1, 0.78, 0, -0.36],
      ...(short
        ? [
            [length * 0.8, 1.13, 0.68, 0, -0.36],
            [length, 0.95, 0.5, 0, -0.37],
            [length + 0.015, 0.03, 0.03, 0, -0.41],
          ]
        : [
            [2.4, 1.18, 0.48, 0, -0.71],
            [length * 0.84, 1.41, 0.41, 0, -0.94],
            [length, 1.4, 0.19, 0, -1.1],
            [length + 0.02, 0.01, 0.02, 0, -1.12],
          ]),
    ],
    (v, a, u) => {
      const curl = princess ? 0.12 : 0;
      v.x += curl * Math.cos(v.y * 5) * Math.sin(a);
      v.z += 0.034 * Math.cos(a * 22);
      v.y -=
        u ** 5 *
        (0.5 + 0.46 * Math.cos(a * 17)) *
        (short ? 0.18 : miko ? 0.2 : 0.55);
    },
  );
  // The sailor and shrine maiden have straight bangs, the other styles sweep to the side.
  const fringe = bob || miko;
  for (const s of [-1, 1]) {
    for (let i = 0; i < 6; i++) {
      const x = 0.055 + i * 0.14,
        tip = fringe ? x : x + 0.19;
      const y = fringe
        ? 0.87 + 0.026 * Math.cos(i * 2) + (i === 5 ? 0.28 : 0)
        : 0.81 + 0.078 * i + (s === 1 ? 0.1 : 0);
      loft(hair, [
        [-0.13, 0.03, 0.04, s * x * 0.42, 0.18],
        [0.12, 0.164, 0.13, s * x * 0.81, 0.762 - x * x * 0.38],
        [0.45, 0.145, 0.14, s * x, 0.932 - x * x * 0.54],
        [y - 0.1, 0.122, 0.094, s * (tip - 0.03), 0.98 - tip * tip * 0.66],
        [y, fringe ? 0.062 : 0.002, 0.018, s * tip, 0.97 - tip * tip * 0.69],
      ]);
    }
    const lockLength = short
      ? length - 0.09
      : miko
        ? 3.1 + t * 1.6
        : 2.64 + t * 1.97;
    for (let i = 0; i < 3; i++) {
      const x = 0.8 + i * 0.106,
        z = 0.435 - i * 0.22;
      const curl = princess ? 0.21 : 0;
      const side = short ? -0.12 : 0.23;
      loft(
        hair,
        [
          [0.25, 0.094, 0.078, s * 0.64, z],
          [0.94, 0.16, 0.192, s * x, z],
          [1.54, 0.144, 0.152, s * (x + 0.05), z + 0.07],
          ...(short
            ? []
            : [
                [2.29, 0.125, 0.147, s * (x + 0.14), z + 0.14],
                [lockLength * 0.89, 0.107, 0.129, s * (x + 0.33), z + 0.32],
              ]),
          [
            lockLength + 0.09 * i,
            miko ? 0.084 : 0.005,
            0.009,
            s * (x + side),
            z + (short ? 0.11 : 0.41),
          ],
        ],
        (v, a, u) => {
          v.x += s * curl * u * Math.sin(v.y * 6);
          v.z += curl * u * Math.cos(v.y * 6);
        },
      );
    }
    if (twins) {
      const tail = 3.25 + 3.45 * t;
      loft(
        hair,
        [
          [0.29, 0.01, 0.03, s * 0.83, -0.13],
          [0.26, 0.25, 0.26, s * 1.23, -0.21],
          [0.8, 0.432, 0.43, s * 1.46, -0.34],
          [2, 0.385, 0.421, s * 1.55, -0.52],
          [tail * 0.81, 0.317, 0.322, s * 1.91, -0.66],
          [tail, 0.01, 0.01, s * 1.71, -0.489],
        ],
        (v, a, u) => {
          v.x += s * (0.09 * Math.cos(4 * v.y) + 0.038 * Math.sin(9 * a));
          v.y -= 0.32 * u ** 4 * (1 + Math.cos(8 * a));
        },
      );
      for (const d of [-1, 1])
        bead(
          dress,
          s * (1.09 + d * 0.143),
          0.38 - d * 0.08,
          0.21,
          0.181,
          0.26,
          0.12,
        ).rotation.z = s * d * 0.76;
      gem(s * 1.08, 0.399, 0.359, 0.136);
    }
    if (style === 1) {
      // A tapered ear with a recessed inner accent and dangling earring.
      loft(skin, [
        [0.79, 0.005, 0.01, 1.82 * s, 0.026],
        [1.07, 0.24, 0.072, 1.45 * s, 0.036],
        [1.34, 0.31, 0.082, 1.184 * s, 0.05],
        [1.52, 0.095, 0.053, 1.05 * s, 0.05],
        [1.56, 0.01, 0.01, 1.04 * s, 0.05],
      ]);
      bead("#dd918a", s * 1.36, 1.2, 0.117, 0.296, 0.065, 0.024).rotation.z =
        -0.66 * s;
      cord(gold, 0.019, [1.21 * s, 1.39, 0.15], [1.215 * s, 1.66, 0.17]);
      gem(s * 1.216, 1.69, 0.175, 0.095);
      for (let j = 0; j < 4; j++) {
        const x = 0.65 + 0.143 * j;
        bead(
          gold,
          x * s,
          0.46 - 0.105 * j,
          0.87 - 0.142 * j,
          0.063,
          0.165,
          0.045,
        ).rotation.z = s * (0.63 - 0.09 * j);
      }
      cord(
        gold,
        0.02,
        [0, 0.545, 1.086],
        [s * 0.46, 0.36, 0.97],
        [s * 0.96, 0.287, 0.547],
      );
    }
    if (miko) {
      const x = 1.006 * s;
      for (let i = 0; i < 5; i++) {
        const a = i * Math.PI * 0.4;
        bead(
          dress,
          x + 0.157 * Math.sin(a),
          0.745 + 0.157 * Math.cos(a),
          0.525,
          0.11,
          0.155,
          0.076,
        ).rotation.z = -a;
      }
      bead(gold, x, 0.75, 0.621, 0.096);
      for (let i = 0; i < 3; i++) {
        const base = s * (1.105 + i * 0.084);
        cord(
          gold,
          0.011,
          [x, 0.77, 0.53],
          [base, 1.22, 0.56],
          [base, 1.86 - 0.12 * i, 0.56],
        );
        for (let j = 0; j < 3; j++)
          bead(
            j === 1 ? dress : pearl,
            base,
            1.81 - 0.12 * i - j * 0.107,
            0.56,
            0.046,
            0.071,
            0.046,
          );
      }
    }
    if (bob) {
      bead(pearl, s * 0.882, 1.497, 0.57, 0.068);
      if (s === 1)
        for (let j = 0; j < 2; j++)
          bead(
            gold,
            0.794,
            0.51 + j * 0.103,
            0.773,
            0.186,
            0.032,
            0.037,
          ).rotation.z = 0.315;
    }
    if (princess) {
      bead(pearl, 0.884 * s, 1.402, 0.597, 0.052);
      cord(gold, 0.015, [0.884 * s, 1.4, 0.597], [0.88 * s, 1.655, 0.605]);
      bead(pearl, 0.88 * s, 1.65, 0.61, 0.077, 0.114, 0.075);
    }
  }
  if (style === 1) gem(0, 0.568, 1.082, 0.1);
  if (princess) {
    // The repeating crown peaks are part of the mesh, visible at any angle.
    loft(
      gold,
      [
        [-0.45, 0.673, 0.673],
        [-0.17, 0.614, 0.614],
        [0.037, 0.56, 0.56],
        [0.04, 0.49, 0.49],
        [-0.17, 0.56, 0.56],
        [-0.45, 0.673, 0.673],
      ],
      (v, a, u) => {
        v.y +=
          0.242 *
          (1 - Math.abs(Math.cos(4 * a)) ** 4) *
          Math.abs(2 * u - 1) ** 2;
      },
    );
    for (let i = 0; i < 8; i++) {
      const a = (i * Math.PI) / 4;
      bead(pearl, 0.673 * Math.sin(a), -0.449, 0.673 * Math.cos(a), 0.042);
      bead(
        dress,
        0.634 * Math.sin(a),
        -0.167,
        0.634 * Math.cos(a),
        0.067,
        0.106,
        0.062,
      );
    }
    for (let i = 0; i < 28; i++) {
      const a = (i * Math.PI) / 14;
      bead(pearl, 0.617 * Math.sin(a), -0.045, 0.617 * Math.cos(a), 0.031);
    }
  }
}
