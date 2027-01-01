import { Vector3 } from "three";
import { sample } from "./atelier";
import { elbowBetween, limb } from "./limb";

const tau = Math.PI * 2;
const vec = (point) => new Vector3(...point);

// One hand rests on the hip and the other hangs loose. Shoulder and wrist are
// placed first, then the elbow is solved for the selected arm length.
export function gothicArms(p, tools, { body }, surface) {
  const { fabric, bead, cord, cloth } = tools;
  const { velvet, satin, lining, lace, metal } = cloth;
  const { skin } = p;
  const length = 3.72 + ((p.arm - 56) / 14) * 0.52;
  const upper = length * 0.51,
    fore = length * 0.49;

  function tube(color, shape, from = 0, to = 1, pad = () => 0, rows = 18) {
    return fabric(
      color,
      (u, v) => shape.section(from + v * (to - from), tau * u, pad(u, v)),
      40,
      rows,
    );
  }
  function finger(points, radius, reference) {
    const last = points.length - 1;
    const shape = limb(
      points,
      points.map((_, i) => radius * (1 - 0.3 * (i / last) ** 2)),
      { reference },
    );
    fabric(
      skin,
      (u, v) => {
        // Round off the fingertip without adding a separate cap.
        const end = Math.max(0, (v - 0.84) / 0.16);
        const shrink =
          radius * 0.7 * (Math.sqrt(Math.max(0, 1 - end * end)) - 1);
        return shape.section(v, tau * u, shrink);
      },
      10,
      20,
    );
  }

  function sleeve(side, shoulder, elbow, wrist) {
    const blend = (a, b, t) => a.clone().lerp(b, t);
    const shape = limb(
      [
        shoulder.clone().add(new Vector3(-0.2 * side, 0.03, 0)),
        shoulder,
        blend(shoulder, elbow, 0.4),
        blend(shoulder, elbow, 0.74),
        elbow,
        blend(elbow, wrist, 0.42),
        wrist,
      ],
      [0.33, 0.333, 0.28, 0.236, 0.205, 0.212, 0.126],
    );
    const ring = (color, t, r, pad) =>
      cord(color, r, ...sample(32, (u) => shape.section(t, tau * u, pad)));
    bead(skin, shoulder.x - 0.17 * side, shoulder.y + 0.03, 0, 0.33, 0.3, 0.31);
    // Draw skin only where it shows, so it cannot pierce the sleeve or glove.
    tube(skin, shape, 0, 0.2, undefined, 14);
    tube(skin, shape, 0.37, 0.59, undefined, 14);
    tube(
      velvet,
      shape,
      0.17,
      0.41,
      (u, v) =>
        0.045 +
        Math.sin(Math.PI * v) * 0.07 * (1 + 0.2 * Math.sin(9 * tau * u)),
    );
    ring(lining, 0.17, 0.017, 0.05);
    ring(metal, 0.405, 0.01, 0.055);
    const frill = fabric(
      lace,
      (u, v) =>
        shape.section(
          0.395 + 0.085 * v,
          tau * u,
          0.056 + 0.085 * v + 0.016 * v * Math.sin(11 * tau * u),
        ),
      132,
      8,
    );
    const { uv } = frill.geometry.attributes;
    for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * 9);
    tube(satin, shape, 0.56, 1, () => 0.02, 34);
    ring(metal, 0.562, 0.011, 0.024);
  }

  // Hand on the hip: follow the dress surface so each finger stays on the cloth.
  {
    const shoulder = new Vector3(1.39 * body + 0.06, 3.04, 0);
    const walk = (from, heading, distance) => {
      let [a, y] = from;
      const steps = 10;
      for (let i = 0; i < steps; i++) {
        const origin = vec(surface(a, y)),
          e = 0.01;
        const across = vec(surface(a - e, y)).distanceTo(origin) / e;
        const down = vec(surface(a, y + e)).distanceTo(origin) / e;
        a -= ((distance / steps) * Math.cos(heading)) / across;
        y += ((distance / steps) * Math.sin(heading)) / down;
      }
      return [a, y];
    };
    const on = ([a, y], lift) => vec(surface(a, y, 0.075 + lift));
    const heel = [1.72, 5.09],
      heading = 0.42;
    const outward = ([a]) => new Vector3(Math.sin(a), 0, Math.cos(a));
    const wrist = on(heel, 0.15).add(new Vector3(0.05, -0.1, -0.04));
    const elbow = elbowBetween(
      shoulder,
      wrist,
      upper,
      fore,
      new Vector3(1, 0.05, -0.72),
    );
    sleeve(1, shoulder, elbow, wrist);
    const middle = walk(heel, heading, 0.2),
      knuckles = walk(heel, heading, 0.43);
    const palm = limb(
      [wrist, on(heel, 0.1), on(middle, 0.076), on(knuckles, 0.05)],
      [0.145, 0.15, 0.185, 0.178],
      { reference: outward(middle), flat: [0.9, 0.62, 0.36, 0.26] },
    );
    tube(satin, palm, 0, 1, undefined, 20);
    for (let i = 0; i < 4; i++) {
      const offset = (i - 1.5) * 0.088;
      const reach = [0.35, 0.42, 0.4, 0.31][i];
      const base = walk(
        walk(heel, heading, 0.35),
        heading + Math.PI / 2,
        offset,
      );
      const angle = heading + (i - 1.5) * 0.09;
      finger(
        [0, 0.35, 0.7, 1].map((t) =>
          on(walk(base, angle, t * (reach + 0.1)), 0.046 - 0.006 * t),
        ),
        0.049,
        outward(knuckles),
      );
    }
    const root = walk(heel, heading, 0.1);
    finger(
      [0, 0.4, 0.75, 1].map((t) =>
        on(walk(root, heading + 1.5 + 0.55 * t, t * 0.4), 0.06 - 0.012 * t),
      ),
      0.056,
      outward(heel),
    );
  }

  // Hanging hand: keep clear of wide hips, with a soft bend at each joint.
  {
    const shoulder = new Vector3(-1.39 * body - 0.06, 2.91, 0);
    const y = shoulder.y + length * 0.965;
    const clear = Math.min(
      ...sample(6, (t) => surface(-1.35, y - 0.9 + 1.7 * t, 0.075)[0]),
    );
    const wrist = new Vector3(
      Math.min(shoulder.x - 0.16, clear - 0.24),
      y,
      0.34,
    );
    const gap = wrist.clone().sub(shoulder);
    if (gap.length() > length * 0.985)
      wrist.copy(shoulder).add(gap.setLength(length * 0.985));
    const elbow = elbowBetween(
      shoulder,
      wrist,
      upper,
      fore,
      new Vector3(-0.5, 0, -1),
    );
    sleeve(-1, shoulder, elbow, wrist);
    const along = new Vector3(0.06, 1, 0.1).normalize();
    const facing = new Vector3(-0.72, 0, 0.7);
    const across = along.clone().cross(facing).normalize();
    const at = (x, down, curl = 0) =>
      wrist
        .clone()
        .addScaledVector(across, x)
        .addScaledVector(along, down)
        .addScaledVector(facing, -curl);
    const palm = limb(
      [wrist, at(0, 0.13), at(0, 0.27), at(0, 0.44, 0.02)],
      [0.145, 0.15, 0.18, 0.165],
      { reference: facing, flat: [1, 0.72, 0.5, 0.36] },
    );
    tube(satin, palm, 0, 1, undefined, 20);
    for (let i = 0; i < 4; i++) {
      const f = i - 1.5;
      const reach = [0.36, 0.43, 0.41, 0.33][i];
      finger(
        [0, 0.36, 0.7, 1].map((t) =>
          at(
            f * (0.083 + 0.03 * t),
            0.37 + reach * t * (1 - 0.1 * t),
            0.015 + (0.1 + 0.035 * i) * t * t,
          ),
        ),
        0.048,
        facing,
      );
    }
    finger(
      [
        at(-0.11, 0.1, 0.02),
        at(-0.2, 0.24, 0.05),
        at(-0.215, 0.37, 0.09),
        at(-0.19, 0.47, 0.13),
      ],
      0.055,
      facing,
    );
  }
}
