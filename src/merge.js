import * as T from "three";

// 색은 정점에, 거칠기와 금속성은 surface 속성에 담아 재질이 달라도 한 번에 그린다.
// 재질을 공유하므로 슬라이더를 움직일 때 셰이더를 다시 컴파일하지 않는다.
const shared = new T.MeshStandardMaterial({
  vertexColors: true,
  side: T.DoubleSide,
});
shared.onBeforeCompile = (shader) => {
  shader.vertexShader = shader.vertexShader
    .replace(
      "#include <common>",
      "#include <common>\nattribute vec2 surface;\nvarying vec2 vSurface;",
    )
    .replace(
      "#include <begin_vertex>",
      "#include <begin_vertex>\nvSurface = surface;",
    );
  shader.fragmentShader = shader.fragmentShader
    .replace("#include <common>", "#include <common>\nvarying vec2 vSurface;")
    .replace(
      "#include <roughnessmap_fragment>",
      "float roughnessFactor = vSurface.x;",
    )
    .replace(
      "#include <metalnessmap_fragment>",
      "float metalnessFactor = vSurface.y;",
    );
};
shared.userData.shared = true;

export function mergeParts(root) {
  const parts = root.children
    .filter(
      (mesh) => mesh.material.isMeshStandardMaterial && !mesh.material.map,
    )
    // 겹친 면의 앞뒤가 바뀌지 않도록 three.js가 그리던 순서를 지킨다.
    .sort((a, b) => a.material.id - b.material.id || a.id - b.id);
  let vertices = 0,
    triangles = 0;
  for (const { geometry } of parts) {
    const count = geometry.attributes.position.count;
    vertices += count;
    triangles += geometry.index ? geometry.index.count : count;
  }
  const position = new Float32Array(vertices * 3),
    normal = new Float32Array(vertices * 3),
    color = new Float32Array(vertices * 3),
    surface = new Float32Array(vertices * 2),
    index = new Uint32Array(triangles);
  const normalMatrix = new T.Matrix3();
  let base = 0,
    at = 0;
  for (const mesh of parts) {
    const { geometry, material } = mesh;
    const source = geometry.attributes,
      count = source.position.count;
    mesh.updateMatrix();
    normalMatrix.getNormalMatrix(mesh.matrix);
    // 슬라이더를 움직일 때마다 15만 개 안팎의 정점을 지나므로 배열을 직접 계산한다.
    const m = mesh.matrix.elements,
      k = normalMatrix.elements,
      from = source.position.array,
      turn = source.normal.array;
    const { r, g, b } = material.color;
    for (let i = 0, n = base * 3; i < count * 3; i += 3, n += 3) {
      const x = from[i],
        y = from[i + 1],
        z = from[i + 2];
      position[n] = m[0] * x + m[4] * y + m[8] * z + m[12];
      position[n + 1] = m[1] * x + m[5] * y + m[9] * z + m[13];
      position[n + 2] = m[2] * x + m[6] * y + m[10] * z + m[14];
      const nx = turn[i],
        ny = turn[i + 1],
        nz = turn[i + 2];
      const u = k[0] * nx + k[3] * ny + k[6] * nz,
        v = k[1] * nx + k[4] * ny + k[7] * nz,
        w = k[2] * nx + k[5] * ny + k[8] * nz;
      const scale = 1 / (Math.sqrt(u * u + v * v + w * w) || 1);
      normal[n] = u * scale;
      normal[n + 1] = v * scale;
      normal[n + 2] = w * scale;
      color[n] = r;
      color[n + 1] = g;
      color[n + 2] = b;
    }
    for (let i = base * 2; i < (base + count) * 2; i += 2) {
      surface[i] = material.roughness;
      surface[i + 1] = material.metalness;
    }
    const indices = geometry.index?.array,
      length = indices ? indices.length : count;
    const mirrored = mesh.matrix.determinant() < 0;
    for (let i = 0; i < length; i++) {
      const corner = mirrored && i % 3 ? i + (i % 3 === 1 ? 1 : -1) : i;
      index[at++] = base + (indices ? indices[corner] : corner);
    }
    base += count;
  }
  const merged = new T.BufferGeometry();
  merged.setAttribute("position", new T.BufferAttribute(position, 3));
  merged.setAttribute("normal", new T.BufferAttribute(normal, 3));
  merged.setAttribute("color", new T.BufferAttribute(color, 3));
  merged.setAttribute("surface", new T.BufferAttribute(surface, 2));
  merged.setIndex(new T.BufferAttribute(index, 1));
  root.remove(...parts);
  root.add(new T.Mesh(merged, shared));
}

export function disposeModel(root) {
  root.traverse((mesh) => {
    if (!mesh.isMesh) return;
    mesh.geometry.dispose();
    if (mesh.material.userData.shared) return;
    mesh.material.map?.dispose();
    mesh.material.dispose();
  });
}
