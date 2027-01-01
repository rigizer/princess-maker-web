// 프린세스 모델 파일이 없어도 불러오기, 모프, 뼈, 재질 연결을 검사할 수 있게
// 코드로만 만드는 시험용 마네킹. 외부 모델의 형상이나 수치는 쓰지 않는다.
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import * as T from "three";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";

globalThis.FileReader ??= class {
  async readAsArrayBuffer(blob) {
    this.result = await blob.arrayBuffer();
    this.onloadend();
  }
};

// [이름, 부모, 모델 좌표]
const skeleton = [
  ["root", null, [0, 0, 0]],
  ["hips", "root", [0, 0.95, 0]],
  ["spine", "hips", [0, 1.05, 0]],
  ["chest", "spine", [0, 1.17, 0]],
  ["upperChest", "chest", [0, 1.28, 0]],
  ["neck", "upperChest", [0, 1.41, 0]],
  ["head", "neck", [0, 1.49, 0]],
];
for (const [side, s] of [
  ["left", 1],
  ["right", -1],
]) {
  skeleton.push(
    [side + "Shoulder", "upperChest", [0.03 * s, 1.37, 0]],
    [side + "UpperArm", side + "Shoulder", [0.15 * s, 1.37, 0]],
    [side + "LowerArm", side + "UpperArm", [0.39 * s, 1.37, 0]],
    [side + "Hand", side + "LowerArm", [0.62 * s, 1.37, 0]],
    [side + "UpperLeg", "hips", [0.09 * s, 0.9, 0]],
    [side + "LowerLeg", side + "UpperLeg", [0.09 * s, 0.49, 0]],
    [side + "Foot", side + "LowerLeg", [0.09 * s, 0.08, 0]],
  );
}
for (let i = 0; i < 5; i++) {
  const x = (i - 2) * 0.05;
  for (let j = 0; j < 4; j++)
    skeleton.push([
      `hair_${i}_${j}`,
      j ? `hair_${i}_${j - 1}` : "head",
      [x * (1 + j * 0.3), 1.6 - j * 0.17, -0.1 - j * 0.02],
    ]);
}
for (let i = 0; i < 8; i++) {
  const a = (i * Math.PI) / 4;
  for (let j = 0; j < 3; j++) {
    const r = 0.15 + j * 0.1;
    skeleton.push([
      `skirt_${i}_${j}`,
      j ? `skirt_${i}_${j - 1}` : "hips",
      [r * Math.sin(a), 0.9 - j * 0.28, r * Math.cos(a)],
    ]);
  }
}

export async function standIn() {
  const scene = new T.Scene(),
    bones = [],
    at = new Map(skeleton.map(([name], i) => [name, i])),
    world = skeleton.map(([, , p]) => new T.Vector3(...p));
  for (const [i, [name, parent]] of skeleton.entries()) {
    const bone = new T.Bone();
    bone.name = name;
    bone.position.copy(world[i]);
    if (parent) {
      bone.position.sub(world[at.get(parent)]);
      bones[at.get(parent)].add(bone);
    }
    bones.push(bone);
  }
  scene.add(bones[0]);
  scene.updateMatrixWorld(true);
  const shared = new T.Skeleton(bones);

  // 지정한 뼈 가운데 가까운 두 개에 거리로 나눠 묶는다.
  function add(name, geometry, pattern, morphs = {}, options = {}) {
    const { position } = geometry.attributes,
      candidates = skeleton
        .map(([bone], i) => [bone, i])
        .filter(([bone]) => pattern.test(bone));
    const index = [],
      weight = [],
      p = new T.Vector3();
    for (let i = 0; i < position.count; i++) {
      p.fromBufferAttribute(position, i);
      const near = candidates
        .map(([, b]) => [b, p.distanceToSquared(world[b]) + 1e-5])
        .sort((x, y) => x[1] - y[1])
        .slice(0, 2);
      const total = near.reduce((sum, [, d]) => sum + 1 / d ** 2, 0);
      for (let j = 0; j < 4; j++) {
        index.push(near[j]?.[0] ?? 0);
        weight.push(near[j] ? 1 / near[j][1] ** 2 / total : 0);
      }
    }
    geometry.setAttribute("skinIndex", new T.Uint16BufferAttribute(index, 4));
    geometry.setAttribute(
      "skinWeight",
      new T.Float32BufferAttribute(weight, 4),
    );
    // 정점색은 색이 아니라 외곽선(R), 빛(G), 윤기(B)의 세기다.
    geometry.setAttribute(
      "color",
      new T.Float32BufferAttribute(
        Array.from({ length: position.count * 3 }, (_, i) => +(i % 3 === 1)),
        3,
      ),
    );
    geometry.morphTargetsRelative = true;
    geometry.morphAttributes.position = Object.entries(morphs).map(
      ([key, move]) => {
        const delta = [];
        for (let i = 0; i < position.count; i++) {
          p.fromBufferAttribute(position, i);
          delta.push(...move(p.x, p.y, p.z));
        }
        const attribute = new T.Float32BufferAttribute(delta, 3);
        attribute.name = key;
        return attribute;
      },
    );
    const mesh = new T.SkinnedMesh(
      geometry,
      new T.MeshStandardMaterial({ name, vertexColors: true, ...options }),
    );
    mesh.name = name + "_mesh";
    scene.add(mesh);
    mesh.bind(shared, new T.Matrix4());
  }
  const lathe = (points, segments = 32) =>
    new T.LatheGeometry(
      points.map(([r, y]) => new T.Vector2(r, y)),
      segments,
    );
  const join = (...parts) => {
    const out = new T.BufferGeometry(),
      data = { position: [], normal: [], uv: [] },
      index = [];
    for (const part of parts) {
      const base = data.position.length / 3;
      for (const key of Object.keys(data))
        for (const value of part.attributes[key].array) data[key].push(value);
      for (const i of part.index.array) index.push(base + i);
    }
    for (const key of Object.keys(data))
      out.setAttribute(
        key,
        new T.Float32BufferAttribute(data[key], key === "uv" ? 2 : 3),
      );
    return out.setIndex(index);
  };
  const bump = (y, center, size) => Math.exp(-(((y - center) / size) ** 2));
  const widen = (center, size, amount) => (x, y, z) => {
    const k = bump(y, center, size) * amount;
    return [x * k, 0, z * k];
  };
  const shape = {
    build_min: (x, y, z) => [-0.1 * x * (y < 1.35), 0, -0.1 * z],
    build_max: (x, y, z) => [0.12 * x * (y < 1.35), 0, 0.12 * z],
    bust_min: widen(1.25, 0.07, -0.12),
    bust_max: widen(1.25, 0.07, 0.12),
    waist_min: widen(1.08, 0.07, -0.2),
    waist_max: widen(1.08, 0.07, 0.2),
    hips_min: widen(0.9, 0.12, -0.15),
    hips_max: widen(0.9, 0.12, 0.12),
  };
  const ages = {
    age_young: (x, y, z) => [-0.06 * x * (y < 1.35), 0, -0.06 * z],
    age_mature: (x, y, z) => [0.03 * x * (y < 1.35), 0, 0.03 * z],
  };
  const gown = { ...shape, ...ages };
  const limbs = [1, -1].flatMap((s) => [
    new T.CapsuleGeometry(0.034, 0.5, 6, 14, 14)
      .rotateZ(Math.PI / 2)
      .translate(0.41 * s, 1.37, 0),
    new T.SphereGeometry(1, 14, 10)
      .scale(0.085, 0.02, 0.04)
      .translate(0.7 * s, 1.37, 0),
    new T.CapsuleGeometry(0.055, 0.8, 6, 12, 10).translate(0.09 * s, 0.46, 0),
  ]);
  add(
    "skin",
    join(
      new T.CylinderGeometry(0.045, 0.06, 0.16, 20, 4).translate(0, 1.43, 0),
      ...limbs,
    ),
    /^(upperChest|neck|head|left|right)/,
    { build_min: shape.build_min, build_max: shape.build_max, ...ages },
    { color: "#ffffff" },
  );
  const jaw = (sign) => (x, y) => [sign * x * 0.16 * bump(y, 1.52, 0.04), 0, 0];
  add(
    "skin_face",
    new T.SphereGeometry(1, 40, 30)
      .scale(0.088, 0.115, 0.1)
      .translate(0, 1.6, 0),
    /^head$/,
    {
      jaw_min: jaw(-1),
      jaw_max: jaw(1),
      age_young: jaw(0.6),
      age_mature: jaw(-0.5),
    },
  );
  const lid = (side) => (x, y) =>
    Math.sign(x) === side ? [0, (1.598 - y) * 0.94, 0] : [0, 0, 0];
  add(
    "iris",
    join(
      ...[1, -1].map((s) =>
        new T.SphereGeometry(1, 18, 12)
          .scale(0.017, 0.024, 0.006)
          .translate(0.037 * s, 1.6, 0.088),
      ),
    ),
    /^head$/,
    {
      blink_L: lid(1),
      blink_R: lid(-1),
      age_young__blink_L: lid(1),
      smile: () => [0, 0, 0],
      joy: (x, y) => [0, (1.606 - y) * 0.94, 0],
    },
  );
  const sheet = new T.CylinderGeometry(
    0.105,
    0.19,
    0.62,
    30,
    16,
    true,
    Math.PI / 2 + 0.25,
    Math.PI - 0.5,
  )
    .scale(1, 1, 0.8)
    .translate(0, 1.33, -0.02);
  const cap = new T.SphereGeometry(1, 34, 18, 0, Math.PI * 2, 0, Math.PI * 0.42)
    .scale(0.108, 0.135, 0.118)
    .translate(0, 1.6, -0.008);
  const lengthen = (amount) => (x, y) => [0, amount * Math.max(0, 1.5 - y), 0];
  add(
    "hair",
    join(cap, sheet),
    /^(head|hair_)/,
    { hair_short: lengthen(0.55), hair_long: lengthen(-0.4) },
    { side: T.DoubleSide },
  );
  add(
    "gown_main",
    lathe(
      [
        [0.44, 0.02],
        [0.4, 0.2],
        [0.33, 0.45],
        [0.24, 0.7],
        [0.17, 0.9],
        [0.12, 1.06],
        [0.118, 1.1],
        [0.14, 1.25],
        [0.13, 1.33],
      ],
      64,
    ),
    /^(hips|spine|chest|upperChest|skirt_)/,
    gown,
    { side: T.DoubleSide },
  );
  add(
    "gown_trim",
    new T.TorusGeometry(0.132, 0.008, 8, 48)
      .rotateX(Math.PI / 2)
      .translate(0, 1.33, 0),
    /^upperChest$/,
    gown,
    { color: "#fff2df" },
  );
  add(
    "metal",
    new T.TorusGeometry(0.085, 0.006, 8, 40)
      .rotateX(Math.PI / 2 - 0.2)
      .translate(0, 1.7, 0),
    /^head$/,
    {},
    { color: "#f2c879", side: T.DoubleSide },
  );
  const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
  return {
    glb: Buffer.from(glb),
    config: { model: "princess.glb", height: 1.72 },
  };
}

// folder를 주면 시험용 마네킹 대신 그 폴더의 princess.json과 princess.glb를 쓴다.
export async function routeStandIn(page, extra = {}, folder) {
  const { glb, config } = folder
    ? {
        glb: readFileSync(join(folder, "princess.glb")),
        config: JSON.parse(readFileSync(join(folder, "princess.json"))),
      }
    : await standIn();
  await page.route("**/models/princess.json", (route) =>
    route.fulfill({ json: { ...config, ...extra } }),
  );
  await page.route("**/models/princess.glb", (route) =>
    route.fulfill({ body: glb, contentType: "model/gltf-binary" }),
  );
}

// 프린세스 파일을 다른 스타일의 이름으로 복사한 모델 폴더를 만든다. 새 모델이 들어오기
// 전에 불러오기와 전환, 스타일별 설정을 검사한다.
export function borrow(folder, names) {
  const from = "public/models/",
    config = JSON.parse(readFileSync(from + "princess.json", "utf8")),
    row = config.figure.table[20];
  row.defaultHeight = 166;
  mkdirSync(join(folder, "models"), { recursive: true });
  for (const name of ["princess.json", config.model ?? "princess.glb"])
    copyFileSync(from + name, join(folder, "models", name));
  for (const name of names)
    writeFileSync(
      join(folder, "models", name + ".json"),
      JSON.stringify({
        ...config,
        model: config.model ?? "princess.glb",
        recommendedPose: "chest",
        materials: { skin_face: { shade: "#b0a0ff" } },
        defaults: { ...config.defaults, age: 20, height: 166, bust: 90 },
        app: {
          colours: {
            skin: "#ffdfce",
            eyes: "#e43569",
            hair: "#362039",
            tip: "#123456",
            dress: "#9b194e",
          },
          lids: "upturned",
          glint: "sparkle",
          poses: {
            chest: { ko: name + " 하나", en: name + " one", ja: name + " 1" },
            open: { ko: name + " 둘", en: name + " two", ja: name + " 2" },
          },
        },
      }),
    );
}
