export function costume(p, tools, sizes) {
  const { dress, styleId: style } = p;
  const { loft, bead, cord, gem, gold } = tools;
  const { waist, body, chest, end } = sizes;
  const white = "#fff8ed",
    red = "#d82046";
  const elf = style === 1,
    sailor = style === 2,
    idol = style === 3,
    princess = style === 4,
    shrine = style === 5;
  function bow(x, y, z, color, r) {
    for (const s of [-1, 1]) {
      bead(
        color,
        x + s * 0.29 * r,
        y,
        z,
        0.343 * r,
        0.227 * r,
        0.099 * r,
      ).rotation.z = -s * 0.27;
      bead(
        color,
        x + s * 0.196 * r,
        y + 0.262 * r,
        z - 0.04,
        0.106 * r,
        0.317 * r,
        0.059 * r,
      ).rotation.z = -s * 0.539;
    }
    gem(x, y, z + 0.076, 0.14 * r);
  }
  if (sailor || shrine) {
    loft(white, [
      [2.276, 0.37, 0.36],
      [2.4, 0.6, 0.459],
      [2.585, 1.32 * body, 0.567],
      [2.85, 1.43 * body, 0.649],
      [3.014, chest + 0.09, 0.819, 0, 0.1],
      [3.39, chest + 0.071, 0.889, 0, 0.14],
      [3.94, 0.95 * body + 0.049, 0.674],
      [4.38, waist + 0.088, 0.574],
    ]);
    if (shrine) {
      loft(dress, [
        [4.156, waist + 0.203, 0.665],
        [4.61, waist + 0.094, 0.603],
        [4.785, waist + 0.1, 0.613],
      ]);
      for (const y of [4.257, 4.32])
        loft(gold, [
          [y, waist + 0.202, 0.672],
          [y + 0.018, waist + 0.202, 0.672],
        ]);
      bow(0, 4.397, 0.784, dress, 0.98);
    } else bow(0, 3.219, 1.104, red, 1.043);
  }
  if (idol) bow(0, 3.197, 1.124, "#951457", 1.026);
  for (const s of [-1, 1]) {
    const shoulder = 1.35 * s * body;
    const sleeve = elf ? dress : white;
    if (sailor || shrine) {
      const path = [
        [s * (sailor ? 0.49 : 0.342), 2.325, 0.305],
        [s * (sailor ? 0.861 : 0.45), 2.59, 0.591],
        [s * (sailor ? 0.532 : 0.308), 2.866, 0.764],
        [s * (sailor ? 0.127 : 0), 3.181, 1.043],
      ];
      if (shrine && s === 1)
        path.push(
          [-0.398, 3.52, 1.011],
          [-0.716, 3.846, 0.541],
          [-0.82, 4.162, 0.248],
        );
      cord(dress, sailor ? 0.164 : 0.101, ...path);
      cord(
        white,
        sailor ? 0.024 : 0.054,
        ...path.map(([x, y, z]) => [x, y, z + (sailor ? 0.157 : 0.077)]),
      );
    }
    if (shrine) {
      loft(white, [
        [2.56, 0.055, 0.061, shoulder * 0.854],
        [2.78, 0.41, 0.421, shoulder],
        [3.61, 0.42, 0.43, shoulder + 0.24 * s],
        [4.88, 0.434, 0.44, shoulder + 0.478 * s],
        [end - 0.214, 0.626, 0.568, shoulder + 0.39 * s, 0.196],
        [end - 0.142, 0.246, 0.218, shoulder + 0.36 * s, 0.3],
      ]);
      for (const y of [3.442, 3.565])
        loft(dress, [
          [y, 0.426, 0.44, shoulder + 0.217 * s],
          [y + 0.069, 0.426, 0.44, shoulder + 0.233 * s],
        ]);
      continue;
    }
    const radius = princess ? 0.533 : 0.399;
    loft(sleeve, [
      [sailor ? 2.524 : 2.72, 0.044, 0.059, shoulder * 0.956],
      [2.94, radius, radius, shoulder + 0.097 * s],
      [3.301, radius, radius, shoulder + 0.161 * s],
      [3.669, 0.309, 0.336, shoulder + 0.232 * s],
    ]);
    for (const y of [3.53, 3.645])
      loft(dress, [
        [y, 0.367, 0.379, shoulder + s * 0.224],
        [y + 0.071, 0.361, 0.371, shoulder + s * 0.243],
      ]);
    if (!sailor) {
      loft(sleeve, [
        [4.619, 0.255, 0.264, shoulder + s * 0.454],
        [4.94, 0.232, 0.241, shoulder + s * 0.49],
        [end, 0.163, 0.176, shoulder + s * 0.35, 0.31],
      ]);
      loft(gold, [
        [4.61, 0.279, 0.283, shoulder + s * 0.454],
        [4.724, 0.275, 0.279, shoulder + s * 0.47],
      ]);
    }
    if (elf) {
      for (let j = 0; j < 4; j++) {
        const x = shoulder + s * (0.039 + 0.159 * j);
        bead(gold, x, 2.91 - j * 0.078, 0.252, 0.104, 0.367, 0.086).rotation.z =
          s * (0.475 + j * 0.164);
      }
      cord(
        gold,
        0.023,
        [0.38 * s, 2.284, 0.18],
        [s * 0.267, 2.573, 0.596],
        [0, 2.841, 0.675],
      );
    }
    if (princess) {
      for (let i = 0; i < 15; i++) {
        const t = i / 14;
        bead(
          white,
          s * t * 0.672,
          2.822 - 0.325 * t * t,
          0.659 - 0.222 * t,
          0.048,
        );
      }
      gem(0, 2.842, 0.689, 0.112);
    }
    if (idol) {
      for (let i = 0; i < 5; i++) {
        const a = i * Math.PI * 0.4;
        bead(
          gold,
          s * 1.007 + 0.115 * Math.sin(a),
          0.663 + 0.115 * Math.cos(a),
          0.673,
          0.052,
          0.139,
          0.057,
        ).rotation.z = -a;
      }
      cord(
        white,
        0.064,
        [s * 0.756, 2.482, 0.352],
        [s * 0.897, 2.656, 0.507],
        [s * 0.929, 3.012, 0.69],
      );
    }
  }
}
