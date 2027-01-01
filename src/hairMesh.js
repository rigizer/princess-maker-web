import * as THREE from "three";
import { hairMaterial } from "./shading";

// Each lock is a curved, flattened tube. Store the whole haircut in one mesh.
// With `flowing`, highlights follow the strands instead of a fixed height.
export function hairMesh(hair, add, { flowing = false } = {}) {
  const positions = [],
    indices = [],
    shades = [],
    uv = [],
    strands = [];
  const tint = new THREE.Color(hair);
  const shine = new THREE.Color("#ffe6f2");
  const light = new THREE.Color();
  let strand = 0;
  function lock(points, brightness = 1, depth = 0.53) {
    const axis = new THREE.CatmullRomCurve3(
      points.map(([x, y, z]) => new THREE.Vector3(x, y, z)),
      false,
      "catmullrom",
    );
    const widths = new THREE.CatmullRomCurve3(
      points.map((p, i) => new THREE.Vector3(i, p[3], 0)),
      false,
      "catmullrom",
    );
    const steps = 8 * (points.length - 1),
      sides = 10;
    const phase = ++strand * 2.39996;
    const tangent = new THREE.Vector3(),
      p = new THREE.Vector3(),
      size = new THREE.Vector3();
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      axis.getPoint(t, p);
      axis.getTangent(t, tangent);
      widths.getPoint(t, size);
      const radius = Math.max(0.0001, size.y);
      const l = Math.hypot(tangent.x, tangent.y) || 1;
      const across = new THREE.Vector3(tangent.y / l, -tangent.x / l, 0),
        out = new THREE.Vector3(0, 0, 1);
      if (flowing) {
        // Lay each ribbon flat against the head, including its sides.
        out.set(p.x, Math.min(0, (p.y - 0.75) * 1.1), p.z);
        across.copy(tangent).cross(out).normalize();
        out.copy(across).cross(tangent).normalize();
      }
      for (let j = 0; j <= sides; j++) {
        const a = (j / sides) * Math.PI * 2;
        const width = Math.cos(a),
          height = Math.sin(a);
        const x = p.x + radius * (width * across.x + height * depth * out.x),
          y = p.y + radius * (width * across.y + height * depth * out.y),
          z = p.z + radius * (width * across.z + height * depth * out.z);
        const glint =
          0.36 + 0.118 * Math.abs(x) + 0.036 * Math.sin(phase + width * 3);
        const flash =
          Math.exp(-(((y - glint) / 0.054) ** 2)) *
          (0.39 + 0.39 * Math.sin(phase + width * 11));
        const sheen = flowing
          ? 0
          : Math.exp(-(((y - glint) / 0.214) ** 2)) * 0.049 +
            flash * 0.297 +
            Math.exp(
              -(
                ((y - 2.617 + 0.146 * width + 0.29 * Math.sin(phase)) / 0.42) **
                2
              ),
            ) *
              0.009;
        const value =
          (0.55 + 0.45 * Math.abs(height)) *
          (0.91 + 0.1 * Math.cos(phase)) *
          (1 - 0.29 * t ** 4);
        light
          .copy(tint)
          .multiplyScalar(value * brightness)
          .lerp(shine, sheen * brightness);
        const n = positions.length / 3;
        positions.push(x, y, z);
        shades.push(light.r, light.g, light.b);
        uv.push((1 + width) / 2, t);
        strands.push(tangent.x, tangent.y, tangent.z, phase);
        if (j && i)
          indices.push(
            n - sides - 2,
            n - 1,
            n,
            n,
            n - sides - 1,
            n - sides - 2,
          );
      }
    }
  }
  function finish() {
    const geo = new THREE.BufferGeometry();
    geo.setIndex(indices);
    for (const [name, arr, count] of [
      ["position", positions, 3],
      ["color", shades, 3],
      ["uv", uv, 2],
    ])
      geo.setAttribute(name, new THREE.Float32BufferAttribute(arr, count));
    if (flowing) {
      geo.setAttribute("strand", new THREE.Float32BufferAttribute(strands, 4));
      geo.computeVertexNormals();
    }
    const mesh = add(geo, hair);
    const canvas = document.createElement("canvas");
    canvas.width = 256;
    canvas.height = 128;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "white";
    ctx.fillRect(0, 0, 256, 128);
    for (let i = 0; i < 20; i++) {
      const x = 128 + 126 * Math.sin(i * 31.77);
      ctx.strokeStyle = i % 4 ? "#270e2220" : "#270e2244";
      ctx.lineWidth = i % 3 ? 1.2 : 3.4;
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.quadraticCurveTo(x + 12 * Math.sin(i), 58, x, 128);
      ctx.stroke();
    }
    const map = new THREE.CanvasTexture(canvas);
    const options = { map, vertexColors: true, side: THREE.DoubleSide };
    mesh.material = flowing
      ? hairMaterial(options)
      : new THREE.MeshBasicMaterial(options);
  }
  return { lock, finish };
}
