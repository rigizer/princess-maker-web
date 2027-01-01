import { drawFace } from "./face";
import { hairMesh } from "./hairMesh";
export function hairstyle(p, tools) {
  const { loft, bead, cord, gem, gold, add } = tools;
  const { hair, skin, styleId: style, dress } = p;
  drawFace(p, tools);
  const t = p.length / 100;
  const bob = style === 2,
    twins = style === 3,
    princess = style === 4,
    miko = style === 5;
  const short = bob || twins;
  const length = short ? 1.91 + t * 1.22 : 3.67 + t * 4.26;
  const pearl = "#fff6e4";
  const { lock, finish } = hairMesh(hair, add);
  // Smooth underlayer leaves the foreground silhouette to the individual locks.
  loft(
    hair,
    [
      [-0.16, 0.018, 0.017],
      [0.015, 0.491, 0.451],
      [0.37, 0.758, 0.714],
      [0.71, 0.899, 0.877],
      [1.432, 0.863, 0.75],
    ],
    (v, a, u) => {
      v.y -= 1.096 * Math.exp(-(a ** 4) * 0.84) * u ** 5;
    },
  );
  const part = [0.027, 0.158, -0.377, -0.199, 0.224, 0.008][style];
  // Cascading locks across the nape, varied in length at the hem.
  for (let i = -9; i <= 9; i++) {
    const w = i / 9,
      phase = i * 2.41,
      base = Math.sqrt(1 - w * w);
    const nape = length - (0.26 + 0.18 * Math.sin(phase)) * (short ? 0.28 : 1);
    const wave = princess ? 0.24 : miko ? 0.026 : 0.132;
    lock(
      [
        [w * 0.14, -0.166, 0.032, 0.031],
        [w * 0.573, 0.05 + 0.233 * w * w, -0.73 * base - 0.06, 0.202],
        [w * 0.957, 0.674 + 0.125 * w * w, -0.93 * base - 0.168, 0.251],
        [w * 1.022, 1.32, -0.813 * base - 0.332, 0.234],
        ...(short
          ? []
          : [
              [w * 1.144, 2.46, -0.424 * base - 0.846, 0.296],
              [
                w * 1.31 + wave * Math.cos(phase),
                nape * 0.735,
                -1.148 + 0.174 * Math.cos(phase),
                0.273,
              ],
            ]),
        [
          w * (short ? 1 : 1.39) + wave * Math.sin(phase),
          nape * 0.93,
          short ? -0.452 : -1.06,
          0.178,
        ],
        [
          w * (short ? 0.862 : 1.52) + 0.1 * Math.sin(phase),
          nape,
          short ? -0.359 : -1.21,
          0.001,
        ],
      ],
      0.73,
      1.07,
    );
  }
  for (const s of [-1, 1]) {
    bead(skin, 0.807 * s, 1.317, -0.016, 0.108, 0.208, 0.072);
    const split = miko || bob;
    for (let j = -2; j <= 2; j++) {
      const z = j * 0.113;
      lock(
        [
          [part * 0.48, -0.203, 0.035, 0.012],
          [s * 0.431, -0.052, z * 0.65, 0.114],
          [s * 0.754, 0.131, z, 0.133],
          [s * 0.939, 0.505, z * 0.96, 0.12],
          [s * 1.01, 0.97, z - 0.054, 0.129],
          [s * 1.048, 1.666, z - 0.21, 0.004],
        ],
        0.83,
        1.248,
      );
    }
    // Sweep away from a shared part. A few fine wisps break up each edge.
    for (let i = 0; i < 7; i++) {
      const f = i / 6,
        phase = Math.sin(i * 4.8 + s);
      const root = part * (1 - f * 0.77);
      const x = s * (0.048 + 0.716 * f);
      const tip = split
        ? 0.835 + 0.063 * phase + 0.463 * f ** 6
        : 0.738 + 0.527 * f + 0.079 * phase;
      const target = split
        ? x + 0.089 * phase
        : s * (0.181 + 0.815 * f + 0.05 * phase);
      const peak = split ? Math.sign(s) * 0.036 : s * (0.114 + f * 0.093);
      const width = 0.137 + 0.027 * phase;
      const path = [
        [root, -0.229 + 0.022 * f, 0.042, 0.005],
        [
          root * 0.885 + x * 0.477,
          -0.138 + 0.177 * f * f,
          0.412 - 0.151 * f,
          0.124,
        ],
        [
          root * 0.676 + x * 0.934,
          0.082 + 0.174 * f,
          0.787 - 0.347 * f * f,
          0.159,
        ],
        [
          root * 0.415 + x + peak * 0.282,
          0.31 + 0.089 * f,
          1.004 - 0.537 * f * f,
          width,
        ],
        [
          root * 0.177 + x + peak * 0.2,
          0.535 + 0.132 * f,
          0.993 - 0.536 * f * f,
          0.118,
        ],
        [target - 0.063 * s, tip - 0.143, 0.971 - 0.51 * f * f, 0.054],
        [target, tip, 0.912 - 0.48 * f * f, 0.001],
      ];
      if (!split && i === 0) {
        path[3][0] = root * 0.68 + 0.095 * s;
        path[4][0] = root * 0.42 + 0.092 * s;
        path[5][0] = 0.227 * s;
        path[6][0] = 0.372 * s;
        path[5][1] = 0.634;
        path[6][1] = 0.829;
      }
      lock(path, 0.99, 0.487);
      if (i % 2 === 1)
        lock(
          path.map(([x, y, z, w], j) => [
            x + (0.033 * Math.cos(j * 0.94) - 0.023) * s,
            y + 0.123 * (j / 6) ** 3,
            z + w * 0.442 + 0.011,
            w * 0.048,
          ]),
          0.846,
        );
    }
    if (!split && s === 1)
      lock(
        [
          [part, -0.196, 0.104, 0.003],
          [part + 0.098, 0.158, 0.946, 0.026],
          [part + 0.069, 0.55, 1.004, 0.034],
          [part - 0.03, 0.815, 0.972, 0.017],
          [part - 0.041, 0.979, 0.924, 0.001],
        ],
        1.11,
      );
    // Longer face-framing locks curve forward over the shoulders.
    for (let i = 0; i < 6; i++) {
      const phase = i * 2.4 + s;
      const f = i / 5;
      const x = 0.706 + 0.316 * f;
      const end = short
        ? length + 0.069 * Math.sin(phase)
        : 2.647 + t * 1.96 + 0.283 * Math.cos(phase);
      const curl = princess ? 0.282 : miko ? 0.057 : 0.156;
      const path = [
        [part * 0.53, -0.189, -0.007, 0.003],
        [0.573 * s, 0.081, 0.343 - 0.381 * f, 0.145],
        [(x + 0.019) * s, 0.725, 0.616 - 0.654 * f, 0.167],
        [s * (x + 0.048), 1.279, 0.602 - 0.719 * f, 0.142],
        ...(short
          ? [
              [s * (x + 0.056), end * 0.827, 0.599 - 0.658 * f, 0.128],
              [s * (x - 0.104), end, 0.655 - 0.675 * f, 0.002],
            ]
          : [
              [s * (x + 0.045 + curl * 0.22), 1.922, 0.669 - 0.533 * f, 0.134],
              [
                s * (x + 0.241 + curl * Math.cos(phase)),
                2.559,
                0.855 - 0.37 * f,
                0.123,
              ],
              [
                s * (x + 0.32 + curl * Math.sin(phase)),
                end * 0.896,
                0.92 - 0.371 * f,
                0.088,
              ],
              [
                s * (x + 0.224 + curl * Math.cos(phase)),
                end,
                0.922 - 0.374 * f,
                0.002,
              ],
            ]),
      ];
      lock(path, 1.04, 0.787);
      if (i % 2 === 0)
        lock(
          path.map(([x, y, z, w], j) => [
            x + s * (0.11 * Math.sin(j) + 0.149 * (f - 0.5)),
            y - 0.053 * Math.cos(j * 1.75),
            z + 0.112,
            w * 0.052,
          ]),
          0.86,
        );
    }
    if (!short) {
      for (let i = 0; i < 2; i++) {
        const shift = 0.132 * i;
        lock(
          [
            [s * 0.812, 0.683, 0.709, 0.022],
            [s * (0.752 + shift), 1.33, 0.671, 0.041],
            [s * (0.691 + shift), 1.873, 0.761, 0.023],
            [s * (0.759 + shift), 2.461, 0.907, 0.036],
            [s * (0.94 + shift), 2.821, 0.991, 0.039],
            [s * (0.87 + shift), 3.2, 1.016, 0.019],
            [s * (0.71 + shift), 3.368, 1.051, 0.001],
          ],
          1.186,
        );
      }
    }
    for (let j = 0; j < 3; j++) {
      const side = s * (1 + j * 0.045);
      lock(
        [
          [part, -0.173, 0.101, 0.001],
          [side * 0.542, 0.001, 0.446, 0.008],
          [side * 0.967, 0.441, 0.28, 0.009],
          [side * 1.052, 1.224, 0.279, 0.005],
          [side * 1.19, 1.77 + j * 0.172, 0.392, 0.001],
        ],
        1.21,
      );
    }
    if (style === 0) {
      const x = s * 0.898;
      cord(
        gold,
        0.009,
        [s * 0.841, 1.134, 0.566],
        [x, 1.437, 0.745],
        [x, 1.72, 0.757],
      );
      for (let i = 0; i < 5; i++)
        bead(
          i === 2 ? dress : gold,
          x,
          1.399 + i * 0.055,
          0.743,
          i === 2 ? 0.051 : 0.021,
        );
      gem(x, 1.806, 0.754, 0.086);
      for (let k = 0; k < 2; k++) {
        const cx = s * (0.975 + k * 0.078),
          cy = 0.462 + k * 0.226,
          cz = 0.542 - 0.066 * k;
        for (let j = 0; j < 13; j++) {
          const a = j * 2.399,
            r = 0.047 * Math.sqrt(j);
          bead(
            j < 6 ? dress : "#681337",
            cx + r * Math.cos(a),
            cy + r * Math.sin(a),
            cz + 0.097 - 0.008 * j,
            0.069,
            0.094,
            0.053,
          ).rotation.z = a;
        }
        bead(gold, cx, cy, cz + 0.15, 0.035);
      }
      for (let k = 0; k < 6; k++) {
        const a = k * 0.311;
        bead(
          gold,
          s * (1.043 + 0.196 * Math.sin(a)),
          0.656 - 0.249 * Math.cos(a),
          0.468,
          0.024,
          0.063,
          0.022,
        ).rotation.z = a * s;
      }
    }
    if (twins) {
      for (let i = -4; i <= 4; i++) {
        const f = i / 4,
          tail = 3.61 + t * 3.212 - 0.286 * Math.cos(i * 2.49);
        lock(
          [
            [0.883 * s, 0.45, -0.097, 0.016],
            [s * (1.36 + 0.15 * f), 0.195, -0.26 + 0.186 * f, 0.169],
            [s * (1.658 + 0.252 * f), 0.87, -0.388 - 0.344 * f, 0.226],
            [s * (1.48 + 0.295 * f), 1.881, -0.49 - 0.18 * f, 0.21],
            [s * (1.847 + 0.335 * f), tail * 0.762, -0.51 - 0.288 * f, 0.195],
            [s * (1.596 + 0.246 * f), tail * 0.922, -0.421 - 0.19 * f, 0.111],
            [s * (1.771 + 0.284 * f), tail, -0.348 - 0.33 * f, 0.001],
          ],
          0.986,
          1.2,
        );
      }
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
        [0, 0.545, 1.124],
        [s * 0.46, 0.36, 1.071],
        [s * 0.96, 0.287, 0.574],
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
      cord(gold, 0.013, [s * 0.867, 1.286, 0.519], [s * 0.831, 1.542, 0.653]);
      bead(pearl, s * 0.831, 1.565, 0.667, 0.055);
      for (let i = 0; i < 6; i++) {
        const a = (i * Math.PI) / 3;
        bead(
          gold,
          s * 0.831 + 0.066 * Math.sin(a),
          1.565 + 0.066 * Math.cos(a),
          0.66,
          0.018,
        );
      }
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
  if (style === 1) gem(0, 0.568, 1.126, 0.1);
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
  finish();
}
