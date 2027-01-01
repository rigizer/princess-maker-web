import * as T from "three";

// A tapered tube with cross-sections perpendicular to its path. `reference`
// sets the flat side, and `flat` scales the depth of each section.
export function limb(points, profile, { reference, flat } = {}) {
  const path = new T.CatmullRomCurve3(points);
  const last = points.length - 1;
  const axis = reference ?? new T.Vector3(0, 0, 1);
  const frames = new Map();
  function frame(t) {
    if (!frames.has(t)) {
      const tangent = path.getTangent(t);
      const right = tangent.clone().cross(axis).normalize();
      frames.set(t, {
        point: path.getPoint(t),
        right,
        front: right.clone().cross(tangent),
      });
    }
    return frames.get(t);
  }
  function along(values, t) {
    const u = t * last,
      i = Math.min(last - 1, Math.floor(u));
    return T.MathUtils.lerp(values[i], values[i + 1], u - i);
  }
  function section(t, a, delta = 0) {
    const { point, right, front } = frame(t);
    const r = along(profile, t) + delta;
    const depth = flat ? along(flat, t) : 1;
    return point
      .clone()
      .addScaledVector(right, r * Math.cos(a))
      .addScaledVector(front, r * depth * Math.sin(a))
      .toArray();
  }
  return { path, section };
}

// Place the elbow between two fixed points, bending towards `pole`.
export function elbowBetween(start, end, upper, fore, pole) {
  const line = end.clone().sub(start);
  const distance = Math.min(line.length(), (upper + fore) * 0.995);
  line.normalize();
  const reach = (upper ** 2 - fore ** 2 + distance ** 2) / (2 * distance);
  const height = Math.sqrt(Math.max(0, upper ** 2 - reach ** 2));
  const bend = pole.clone().addScaledVector(line, -pole.dot(line)).normalize();
  return start
    .clone()
    .addScaledVector(line, reach)
    .addScaledVector(bend, height);
}
