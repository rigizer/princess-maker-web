import { arm } from "./arms";
import { batchCostume, ornaments } from "./atelier";
import * as T from "three";
import { hairstyle } from "./hairstyle";
import { costume } from "./costume";
import { gothicDress } from "./gothicDress";
import { gothicArms } from "./gothicArms";
import { gothicHair } from "./gothicHair";
import { gothicCloth } from "./gothicCloth";
import { skinMaterial } from "./shading";
export function createPrincess(p) {
  const root = new T.Group();
  const { skin, eyes } = p,
    gold = "#ffd492";
  const materials = new Map();
  // The redesigned look is limited to the gothic pilot until it is approved.
  const pilot = p.styleId === 0;
  if (pilot) materials.set(skin, skinMaterial({ color: skin }));
  function add(geo, color, x = 0, y = 0, z = 0) {
    if (color.isMaterial) materials.set(color, color);
    if (!materials.has(color))
      materials.set(
        color,
        new T.MeshStandardMaterial({
          ...(typeof color === "string" ? { color } : { map: color }),
          side: T.DoubleSide,
          roughness: color === gold ? 0.28 : color === skin ? 0.91 : 0.675,
          metalness: color === gold ? 0.32 : 0,
        }),
      );
    const mesh = new T.Mesh(geo, materials.get(color));
    mesh.position.set(x, y, z);
    root.add(mesh);
    return mesh;
  }
  const sphere = new T.SphereGeometry(1, 16, 12);
  function bead(color, x, y, z, w, h = w, d = w) {
    const m = add(sphere, color, x, y, z);
    m.scale.set(w, h, d);
    return m;
  }
  function cord(color, r, ...points) {
    add(
      new T.TubeGeometry(
        new T.CatmullRomCurve3(points.map((a) => new T.Vector3(...a))),
        Math.max(14, points.length),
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
  function gem(x, y, z, r) {
    add(new T.OctahedronGeometry(r), gold, x, y, z).scale.y = 1.42;
    add(new T.OctahedronGeometry(0.73 * r), eyes, x, y, z + 0.34 * r).scale.y =
      1.42;
  }

  const tools = { gem, loft, add, bead, cord, gold };
  Object.assign(tools, ornaments(p, tools));
  const sizes = { body, waist, hip, chest: 1.176 * body * bust };
  if (pilot) {
    tools.cloth = gothicCloth(p.dress);
    gothicArms(p, tools, sizes, gothicDress(p, tools, sizes));
  } else {
    costume(p, tools, sizes);
    for (const side of [-1, 1]) arm(p, tools, sizes, side);
  }
  batchCostume(root);
  if (pilot) gothicHair(p, tools);
  else hairstyle(p, tools);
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
