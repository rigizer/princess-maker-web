import * as T from "three";
import { sample } from "./atelier";

// Use cross-sections perpendicular to the arm to keep a rounded elbow as it bends.
export function arm(p, tools, { body, hip }, side) {
  const { fabric, bead, cord, gold, rose, jewel } = tools;
  const { skin, dress, styleId } = p;
  const raised = side === 1;
  const tone = ["#271328", dress, "#fff6ea", "#fff1ec", "#fff4eb", "#fff5eb"][
    styleId
  ];
  const accent = styleId === 0 ? "#991d49" : dress;
  const reach = (p.arm - 56) / 20;
  const shoulder = side * 1.39 * body;
  const h = raised ? -0.07 : 0.045;
  const center = (x, y, z = 0) => new T.Vector3(shoulder + side * x, y + h, z);
  const wrist = raised
    ? new T.Vector3(hip + 0.13, 5.58 + 0.31 * reach, 0.67)
    : center(0.39 + reach * 0.16, 7.1 + reach * 0.85, 0.48);
  const path = new T.CatmullRomCurve3([
    center(-0.16, 2.82),
    center(0.07, 2.98),
    center(0.21, 3.4),
    raised
      ? center(0.56 + 0.15 * reach, 4.04, -0.04)
      : center(0.34, 4.04, 0.02),
    raised
      ? center(0.82 + 0.28 * reach, 4.54, -0.08)
      : center(0.46, 4.77 + 0.33 * reach, 0.01),
    raised
      ? center(0.6 + 0.19 * reach, 4.86, 0.18)
      : center(0.49, 5.29 + 0.46 * reach, 0.13),
    wrist,
  ]);
  const profile = [0.335, 0.333, 0.29, 0.251, 0.218, 0.234, 0.139];
  const frameCache = new Map();
  function frame(t) {
    if (!frameCache.has(t)) {
      const tangent = path.getTangent(t);
      const right = new T.Vector3(tangent.y, -tangent.x, 0).normalize();
      frameCache.set(t, {
        point: path.getPoint(t),
        right,
        front: right.clone().cross(tangent),
      });
    }
    return frameCache.get(t);
  }
  function section(t, a, delta = 0) {
    const { point, right, front } = frame(t);
    const u = t * 6,
      i = Math.min(5, Math.floor(u));
    const r = T.MathUtils.lerp(profile[i], profile[i + 1], u - i) + delta;
    return point
      .clone()
      .addScaledVector(right, r * Math.cos(a))
      .addScaledVector(front, r * Math.sin(a))
      .toArray();
  }
  const twopi = Math.PI * 2;
  function sleeve(color, start, stop, padding, steps = 18) {
    fabric(
      color,
      (u, v) => section(start + v * (stop - start), twopi * u, padding(u, v)),
      48,
      steps,
    );
  }
  function stripe(color, t, r, offset) {
    cord(color, r, ...sample(32, (u) => section(t, twopi * u, offset)));
  }
  bead(skin, shoulder - 0.07 * side, 2.91 + h, 0, 0.392, 0.31, 0.338);
  sleeve(skin, 0, 1, () => 0, 42);
  if (styleId === 5) {
    sleeve(
      tone,
      0,
      0.98,
      (u, v) => 0.075 + 0.29 * v * v + 0.035 * Math.cos(twopi * 8 * u),
      40,
    );
    for (const t of [0.23, 0.27, 0.947, 0.965])
      stripe(dress, 0.01 + t, 0.024, 0.075 + 0.29 * t * t + 0.025);
  } else {
    const start = styleId === 2 ? 0.015 : 0.18;
    const puff = styleId === 4 ? 0.19 : styleId === 0 ? 0.055 : 0.104;
    sleeve(
      tone,
      start,
      0.418,
      (u, v) =>
        0.055 +
        Math.sin(Math.PI * v) * puff * (1 + 0.21 * Math.sin(14 * Math.PI * u)),
    );
    for (const t of [start, 0.39, 0.42]) stripe(accent, t, 0.034, 0.064);
    stripe(gold, 0.41, 0.012, 0.092);
    const frill = styleId === 0 ? accent : tone;
    fabric(
      frill,
      (u, v) =>
        section(
          0.388 + v * (0.055 + 0.009 * Math.cos(12 * twopi * u)),
          u * twopi,
          0.075 + 0.066 * v + 0.024 * Math.sin(12 * twopi * u),
        ),
      96,
      6,
    );
    if (styleId === 0 || styleId === 4 || styleId === 3)
      rose(...section(0.27, 1.54, 0.14), 0.155, accent);
    if (styleId !== 2) {
      sleeve(tone, 0.555, 1, () => 0.019, 20);
      stripe(gold, 0.558, 0.019, 0.022);
      stripe(gold, 0.58, 0.009, 0.02);
      stripe(gold, 0.978, 0.022, 0.028);
      jewel(...section(0.96, 1.57, 0.036), 0.058);
    }
  }
  if (raised) {
    const elbow = path.getPoint(4 / 6);
    bead(styleId === 2 ? skin : tone, ...elbow.toArray(), 0.223, 0.229, 0.233);
  }
  const bend = raised ? 0.96 : 0.17;
  const local = (x, y, z) => [
    wrist.x + side * (x * Math.cos(bend) - y * Math.sin(bend)),
    wrist.y + x * Math.sin(bend) + y * Math.cos(bend),
    wrist.z + z,
  ];
  const palm = bead(skin, ...local(0, 0.156, 0.056), 0.162, 0.241, 0.116);
  palm.rotation.z = side * bend;
  for (let i = 0; i < 4; i++) {
    const length = [0.297, 0.331, 0.296, 0.217][i];
    const x = (i - 1.5) * 0.074;
    const y = 0.31 - 0.03 * Math.abs(i - 1);
    const finger = bead(
      skin,
      ...local(x, y + length * 0.39, 0.098),
      0.041,
      length * 0.63,
      0.055,
    );
    finger.rotation.z = side * (bend - x * 1.4);
    bead(
      "#eb96a1",
      ...local(1.16 * x, y + length * 0.77, 0.132),
      0.024,
      0.039,
      0.011,
    ).rotation.z = side * bend;
  }
  bead(skin, ...local(-0.136, 0.157, 0.017), 0.07, 0.152, 0.063).rotation.z =
    side * (bend + 0.52);
}
