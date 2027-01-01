import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

// A parameterised fabric panel. Its edge curves can be reused for piping and lace.
export function fabricSurface(add, color, point, columns = 64, rows = 12) {
  const geometry = new T.PlaneGeometry(1, 1, columns, rows);
  const { position } = geometry.attributes;
  for (let i = 0; i <= columns; i++) {
    for (let j = 0; j <= rows; j++) {
      position.setXYZ(j * (columns + 1) + i, ...point(i / columns, j / rows));
    }
  }
  geometry.computeVertexNormals();
  return add(geometry, color);
}

export function sample(count, point) {
  return Array.from({ length: count + 1 }, (_, i) => point(i / count));
}

// Keep the movable head separate. Combine fixed dress ornaments by material so
// strands of beads and lace do not each cost a separate draw call.
export function batchCostume(root) {
  const groups = new Map();
  for (const mesh of root.children) {
    if (!mesh.geometry.index) continue;
    if (!groups.has(mesh.material)) groups.set(mesh.material, []);
    groups.get(mesh.material).push(mesh);
  }
  for (const [material, meshes] of groups) {
    if (meshes.length < 4) continue;
    const geometries = meshes.map((mesh) => {
      mesh.updateMatrix();
      return mesh.geometry.clone().applyMatrix4(mesh.matrix);
    });
    const merged = mergeGeometries(geometries);
    if (!merged) continue;
    root.remove(...meshes);
    root.add(new T.Mesh(merged, material));
  }
}

export function ornaments(p, tools) {
  const { add, bead, cord, gold } = tools;
  function fabric(color, point, cols, rows) {
    return fabricSurface(add, color, point, cols, rows);
  }
  function jewel(x, y, z, r, color = p.eyes) {
    bead(gold, x, y, z, r, r * 1.26, 0.48 * r);
    bead(color, x, y, z + 0.16 * r, 0.8 * r, 1.03 * r, 0.58 * r);
    bead(
      "#fffbe9",
      x - 0.24 * r,
      y - 0.42 * r,
      z + 0.68 * r,
      0.175 * r,
      0.205 * r,
      0.07 * r,
    );
  }
  function rose(x, y, z, r, tone) {
    for (let ring = 0; ring < 2; ring++) {
      const n = ring ? 5 : 7;
      for (let j = 0; j < n; j++) {
        const a = (j / n) * Math.PI * 2 + ring;
        const size = ring ? 0.6 : 1;
        bead(
          tone,
          x + r * size * 0.63 * Math.sin(a),
          y + r * size * 0.63 * Math.cos(a),
          z + 0.34 * r * ring,
          0.5 * r * size,
          0.39 * r * size,
          0.31 * r,
        ).rotation.z = -a + 0.42;
      }
    }
    bead(gold, x, y, z + 0.64 * r, 0.22 * r);
  }
  function bow(x, y, z, tone, r) {
    for (const s of [-1, 1]) {
      const loop = (u, v) => [
        x + s * r * (0.06 + 0.62 * u - 0.06 * Math.sin(v * Math.PI)),
        y + r * (0.5 - v) * (0.18 + 0.47 * u) - r * 0.09 * u,
        z +
          r *
            (0.07 +
              0.17 * Math.sin(Math.PI * u) -
              0.11 * u +
              0.045 * Math.sin(v * 3 * Math.PI)),
      ];
      fabric(tone, loop, 16, 16);
      for (const v of [0.08, 0.92])
        cord(gold, 0.008 * r, ...sample(16, (u) => loop(u, v)));
      fabric(
        tone,
        (u, v) => [
          x + s * r * (0.08 + 0.25 * v + u * 0.22),
          y + r * (0.03 + v * (0.75 - 0.15 * Math.sin(u * Math.PI))),
          z -
            r *
              (0.08 +
                0.24 * v -
                0.095 * Math.sin(v * Math.PI) +
                0.028 * Math.cos(u * 2 * Math.PI)),
        ],
        8,
        14,
      );
    }
    jewel(x, y, z + 0.18 * r, 0.145 * r);
  }
  return { fabric, jewel, rose, bow };
}
