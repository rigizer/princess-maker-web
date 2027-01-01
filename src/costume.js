import * as T from "three";
import { sample } from "./atelier";

const tau = Math.PI * 2;
const pearl = "#fff9ef";
const velvet = "#28152c";

// One interpolated silhouette anchors the fabric, beadwork and fitted seams.
export function silhouette(style, { body, waist, hip, chest }) {
  const flare = [1.16, 0.86, 0.72, 1.31, 1.53, 0.73][style];
  const profile = [
    [1.61, 0.315, 0.317],
    [2.09, 0.321, 0.312],
    [2.29, 0.34, 0.334],
    [2.42, 0.52, 0.386],
    [2.55, 0.988 * body, 0.451],
    [2.65, 1.407 * body, 0.508],
    [2.81, 1.488 * body, 0.567],
    [3, 1.25 * body, 0.682, 0.072],
    [3.34, chest, 0.808, 0.139],
    [3.64, chest * 0.957, 0.763, 0.12],
    [4.04, 0.929 * body, 0.597, 0.04],
    [4.69, waist, 0.5],
    [5.12, waist + 0.099, 0.574],
    [5.72, hip, 0.738],
    [6.24, hip + 0.13, 0.813],
    [7.4, hip + 0.26 * flare, 0.94],
    [9.2, hip + 0.67 * flare, 1.206],
    [11.52, hip + 1.27 * flare, 1.51],
  ];
  return function shape(y, k) {
    const i = Math.max(
      0,
      profile.findLastIndex((row) => row[0] <= y),
    );
    const x = (j) =>
      profile[Math.max(0, Math.min(profile.length - 1, j))][k] ?? 0;
    if (i === profile.length - 1) return x(i);
    const t = (y - profile[i][0]) / (profile[i + 1][0] - profile[i][0]);
    const m = (x(i + 1) - x(i - 1)) * 0.5,
      n = (x(i + 2) - x(i)) * 0.5;
    return (
      x(i) +
      t *
        (m +
          t *
            (3 * (x(i + 1) - x(i)) -
              2 * m -
              n +
              t * (m + n - 2 * (x(i + 1) - x(i)))))
    );
  };
}

export function costume(p, tools, { body, waist, hip, chest }) {
  const { skin, dress, styleId: style } = p;
  const { loft, fabric, cord, bead, gold, rose, bow, jewel } = tools;
  const covered = style === 2 || style === 5;
  const trim = [velvet, "#183c44", dress, "#fff0e6", "#fff2db", dress][style];
  const lining = style === 0 ? "#49162d" : pearl;
  const shape = silhouette(style, { body, waist, hip, chest });
  function vertex(a, y, lift = 0) {
    const shoulder = Math.exp(-((y - 2.8) ** 2) / 0.32);
    const tilt = -0.064 * Math.sin(a) * shoulder;
    const sway = 0.14 * Math.exp(-((y - 6) ** 2) / 3);
    const folds =
      Math.max(0, y - 5.1) *
      (0.025 * Math.sin((style === 5 ? 24 : 18) * a + 0.16 * y) +
        0.014 * Math.cos(9 * a - 0.3 * y));
    const seam =
      0.036 * Math.sin(a * 12) * Math.exp(-((y - 4.08) ** 2) / 0.076);
    return [
      sway + (shape(y, 1) + lift + folds) * Math.sin(a),
      y + tilt,
      shape(y, 3) + (shape(y, 2) + lift + folds + seam) * Math.cos(a),
    ];
  }
  function border(color, width, height, lift) {
    cord(
      color,
      width,
      ...sample(86, (u) =>
        vertex((u - 0.5) * tau, height((u - 0.5) * tau), lift),
      ),
    );
  }
  function band(color, top, bottom, lift, rows = 8, columns = 96) {
    fabric(
      color,
      (u, v) => {
        const a = (u - 0.5) * tau;
        return vertex(
          a,
          T.MathUtils.lerp(top(a), bottom(a), v),
          typeof lift === "function" ? lift(a, v) : lift,
        );
      },
      columns,
      rows,
    );
  }
  band(
    skin,
    () => 1.61,
    () => 3.41,
    0,
    40,
  );
  const edge = (a) =>
    covered
      ? 2.29
      : 3.051 + 0.201 * Math.exp(-a * a * 12) - 0.11 * Math.sin(a) ** 2;
  band(covered ? pearl : dress, edge, () => 4.84, 0.012, 44);
  if (!covered) {
    const ruffle = (a, v) => 0.048 + 0.024 * Math.cos(38 * a) + v * 0.042;
    band(
      trim,
      (a) => edge(a) - 0.112 - 0.026 * Math.cos(38 * a),
      (a) => edge(a) + 0.084,
      ruffle,
      6,
      228,
    );
    border(gold, 0.014, (a) => edge(a) + 0.091, 0.092);
    border(gold, 0.008, (a) => edge(a) + 0.135, 0.046);
    for (let i = -21; i <= 21; i++) {
      const a = i * 0.082;
      bead(pearl, ...vertex(a, edge(a) + 0.018, 0.132), 0.023);
    }
    for (const s of [-1, 1]) {
      for (const a of [0.47, 0.61, 1.14]) {
        cord(
          a === 0.61 ? gold : trim,
          a === 0.61 ? 0.008 : 0.017,
          ...sample(28, (t) =>
            vertex(
              s * (a + 0.108 * Math.sin(Math.PI * t)),
              edge(a) + 0.12 + (4.48 - edge(a) - 0.12) * t,
              0.04,
            ),
          ),
        );
      }
      if (style === 0) {
        for (let i = 0; i < 3; i++) {
          const a = s * (0.18 + 0.163 * i);
          rose(...vertex(a, edge(a) - 0.014, 0.132), 0.133 - i * 0.019, dress);
        }
      }
      if (style === 3)
        cord(
          pearl,
          0.047,
          ...sample(16, (t) =>
            vertex(s * (0.879 - 0.133 * t), 2.53 + 0.54 * t, 0.049),
          ),
        );
    }
    if (style === 0 || style === 3) {
      band(
        trim,
        () => 2.09,
        () => 2.244,
        0.019,
      );
      for (const y of [2.095, 2.239]) border(gold, 0.009, () => y, 0.026);
      jewel(0, 2.256, 0.394, 0.084);
    }
    for (let j = 0; j < 2; j++) {
      const chain = sample(40, (t) => {
        const a = (t - 0.5) * 2.94;
        return vertex(a, 2.724 + 0.109 * j - 0.302 * Math.sin(a) ** 2, 0.027);
      });
      cord(gold, 0.009, ...chain);
      if (style === 4 || style === 0)
        for (const point of chain) bead(pearl, ...point, j ? 0.027 : 0.022);
    }
    jewel(0, 2.848, 0.601, 0.096);
    if (style === 3) bow(0, 3.319, 1.009, "#a41658", 0.889);
    else jewel(0, 3.334, 1.017, 0.15);
  } else {
    const shrine = style === 5;
    for (const s of [-1, 1]) {
      const collar = (u, v) => {
        const a =
          s *
          ((shrine ? 0.97 : 1.24) * (1 - u) +
            (0.56 - v) * (shrine ? 0.26 : 0.46));
        return vertex(
          a,
          2.419 + u * 0.86,
          0.055 + 0.022 * Math.sin(v * Math.PI),
        );
      };
      fabric(dress, collar, 32, 10);
      for (const v of [0.15, 0.86])
        cord(pearl, 0.012, ...sample(26, (u) => collar(u, v)));
    }
    if (!shrine) {
      fabric(
        dress,
        (u, v) => vertex(Math.PI + (u - 0.5) * 1.71, 2.34 + 0.92 * v, 0.038),
        40,
        20,
      );
      for (const y of [3.11, 3.194])
        cord(
          pearl,
          0.013,
          ...sample(36, (u) => vertex(Math.PI + (u - 0.5) * 1.71, y, 0.051)),
        );
    }
    if (shrine) {
      const fold = (u, v) =>
        vertex(-u * 0.92 - 0.234 * v, 3.216 + u * 1.174, 0.044);
      fabric(dress, fold, 24, 6);
      cord(pearl, 0.032, ...sample(24, (u) => fold(u, 0.5)));
    } else bow(0, 3.294, 0.994, "#d51f45", 1.032);
  }
  const lower = (a) => 4.987 + 0.24 * Math.exp(-4 * a * a);
  const upper = (a) => 4.304 + 0.092 * Math.cos(4 * a);
  band(
    dress,
    () => 4.679,
    () => 11.52,
    0.016,
    62,
    128,
  );
  fabric(
    lining,
    (u, v) => {
      const [x, y, z] = vertex((u - 0.5) * tau, 11.52, 0.016);
      return [x * (1 - v), y, z * (1 - v)];
    },
    128,
    2,
  );
  band(trim, upper, lower, 0.048, 12);
  for (const line of [upper, lower]) {
    border(gold, 0.018, line, 0.05);
    border(
      gold,
      0.008,
      (a) => line(a) + (line === upper ? 0.054 : -0.054),
      0.05,
    );
  }
  if ([0, 1, 3, 4].includes(style)) {
    for (const s of [-1, 1]) {
      for (let i = 0; i < 4; i++) {
        const y = 4.442 + i * 0.161;
        bead(gold, ...vertex(s * 0.186, y, 0.078), 0.034);
        cord(
          dress,
          0.017,
          ...sample(12, (t) =>
            vertex(0.186 * s * (1 - 2 * t), y + 0.161 * t, 0.083),
          ),
        );
      }
      cord(
        gold,
        0.011,
        ...sample(16, (t) =>
          vertex(
            s * 0.472,
            upper(0.472) + (lower(0.472) - upper(0.472)) * t,
            0.058,
          ),
        ),
      );
    }
  }
  if (style === 5) bow(0.1, 4.652, 0.743, dress, 1.034);
  else jewel(0.07, 5.137, 0.678, 0.144);
  for (const s of [-1, 1]) {
    for (let i = 0; i < 2; i++) {
      const chain = sample(36, (t) =>
        vertex(
          s * t * 1.62,
          5.126 + (0.51 + 0.177 * i) * Math.sin(Math.PI * t * 0.89),
          0.067,
        ),
      );
      cord(gold, 0.011, ...chain);
      if (!i)
        for (let j = 0; j < chain.length; j += 2)
          bead(pearl, ...chain[j], 0.026);
    }
    if (style === 1)
      for (let i = 0; i < 4; i++) {
        bead(
          gold,
          s * (1.454 + 0.103 * i),
          2.884 - 0.053 * i,
          0.302,
          0.081,
          0.285,
          0.078,
        ).rotation.z = s * (0.51 + i * 0.124);
      }
  }
  if (style === 0 || style === 3 || style === 4) {
    const lace = (a) => 7.02 + 0.34 * Math.cos(4 * a);
    for (let layer = 0; layer < (style === 3 ? 3 : 1); layer++) {
      const edge = (a) => lace(a) + layer * 0.85;
      band(
        trim,
        (a) => edge(a) - 0.09,
        (a) => edge(a) + 0.072 + 0.051 * Math.sin(46 * a),
        (a) => 0.047 + 0.025 * Math.sin(46 * a),
        5,
        240,
      );
      border(gold, 0.015, (a) => edge(a) - 0.09, 0.074);
      border(gold, 0.01, (a) => edge(a) - 0.159, 0.074);
    }
  }
  for (const y of [10.96, 11.39]) {
    band(
      lining,
      () => y - 0.085,
      () => y,
      0.034,
    );
    border(gold, 0.018, () => y, 0.052);
  }
}
