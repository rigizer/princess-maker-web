// 프린세스의 부드러운 삽화풍 명암. 카메라는 고정되고 모델이 돌기 때문에 시점 공간의
// 법선만으로 빛을 계산한다. 모델을 만들 때 쓰는 보기 도구도 이 파일을 그대로 쓴다.
import * as T from "three";

const front = new T.Vector3(-0.3, 0.42, 0.86).normalize(),
  up = new T.Vector3(0, 1, 0);
const light = { value: front.clone() };
export const lineScale = { value: 1 }; // 0이면 외곽선이 사라진다
export const brow = { value: new T.Color(1, 1, 1) }; // 눈썹에 입히는 머리색
const unit = { value: 0.001 }; // 기기 픽셀 하나의 길이(m)

// 빛은 대부분 카메라를 따라오고 모델이 돌 때 조금만 흔들린다.
export function turnLight(radians) {
  light.value
    .copy(front)
    .applyAxisAngle(
      up,
      0.2 * Math.sin(radians) - 0.2 * (1 - Math.cos(radians)),
    );
}
export function setPixelSize(metres) {
  unit.value = metres;
}

// shade: 그늘에서 바탕색에 곱하는 색. ramp: 명암이 바뀌기 시작하고 끝나는 빛과의
// 코사인. round: 법선을 공 모양으로 굽히는 정도(얼굴 전용).
export const kinds = {
  skin: {
    shade: "#f9d9e0",
    ramp: [-0.45, 0.72],
    glow: "#ff9aa8",
    glowPower: 0.03,
    rim: 0.1,
    line: "#a8605f",
    width: 0.0009,
  },
  face: {
    shade: "#f9d9e0",
    ramp: [-0.7, 0.45],
    glow: "#ff9aa8",
    glowPower: 0.03,
    rim: 0.05,
    line: "#a8605f",
    width: 0.0008,
    round: 0.9,
  },
  hair: {
    shade: "#d9b3c4",
    ramp: [-0.45, 0.65],
    rim: 0.16,
    gloss: 0.5,
    line: "#8d5a68",
    width: 0.0009,
  },
  cloth: {
    shade: "#c4bbec",
    ramp: [-0.35, 0.8],
    rim: 0.12,
    line: "#77699c",
    width: 0.0009,
  },
  metal: {
    shade: "#d89a6c",
    ramp: [-0.2, 0.4],
    rim: 0.25,
    shine: 0.55,
    line: "#8a5a35",
    width: 0,
  },
  flat: { flat: true, line: "#000000", width: 0 },
};
const byName = {
  skin: "skin",
  skin_face: "face",
  face: "flat",
  brow: "flat",
  iris: "flat",
  eyes: "flat",
  hair: "hair",
  metal: "metal",
};
export const kindOf = (m) =>
  m.userData?.soft_kind ?? byName[m.name.replace(/\.\d+$/, "")] ?? "cloth";

const head = /* glsl */ `
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#if !defined(USE_COLOR) && !defined(USE_COLOR_ALPHA)
  #define MASK vec3(1.0)
#else
  #define MASK color.rgb
#endif
varying vec2 vUvSoft;
varying vec3 vMask;
uniform mat3 uMapMatrix;`;
const body = /* glsl */ `
  #include <morphnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  #include <skinning_vertex>
  vUvSoft = (uMapMatrix * vec3(uv, 1.0)).xy;
  vMask = MASK;
  vec4 eye = modelViewMatrix * vec4(transformed, 1.0);`;

const vertexShader =
  head +
  /* glsl */ `
uniform mat4 uBind;
uniform vec4 uRound; // 중심, 세기
uniform vec2 uRoundY; // x보다 아래는 굽히지 않고 y보다 위는 모두 굽힌다
varying vec3 vN;
varying vec3 vP;
void main() {
  vP = (uBind * vec4(position, 1.0)).xyz;
  #include <beginnormal_vertex>
  #ifdef SOFT_ROUND
    vec3 ball = normalize((vP - uRound.xyz) * vec3(1.0, 0.45, 1.0));
    objectNormal = mix(normalize(objectNormal), ball, uRound.w * smoothstep(uRoundY.x, uRoundY.y, vP.y));
  #endif
` +
  body +
  /* glsl */ `
  vN = normalMatrix * objectNormal;
  gl_Position = projectionMatrix * eye;
}`;

const fragmentShader = /* glsl */ `
#include <common>
uniform vec3 uColor, uShade, uGlow, uLight, uBrow;
uniform vec2 uRamp;
uniform float uRim, uGloss, uShine, uCut, uOpacity;
uniform sampler2D uMap, uShadeMap;
varying vec2 vUvSoft;
varying vec3 vMask, vN, vP;
void main() {
  vec4 texel = vec4(1.0);
  #ifdef SOFT_MAP
    texel = texture2D(uMap, vUvSoft);
  #endif
  #ifdef SOFT_CUT
    // 경계를 한 픽셀 폭으로 좁혀 MSAA로 다듬는다. 투명한 캔버스에서도 밝은 테두리가
    // 생기지 않게 색에 알파를 곱해 섞으므로, 덮는 비율과 곱해 제값이 되는 제곱근을 쓴다.
    texel.a = clamp((texel.a - uCut) / max(fwidth(texel.a), 1e-4) + 0.5, 0.0, 1.0);
    texel.a = sqrt(texel.a);
  #endif
  if (texel.a < 0.004) discard;
  vec3 base = texel.rgb * uColor;
  #ifdef SOFT_FLAT
    // 정점색 B가 0이면 머리색을 입는다. 눈썹이 얼굴 텍스처와 드로우콜을 함께 쓴다.
    base *= mix(uBrow, vec3(1.0), vMask.b);
  #endif
  vec3 color = base;
  #ifndef SOFT_FLAT
    vec3 n = normalize(vN);
    #ifdef DOUBLE_SIDED
      if (!gl_FrontFacing) n = -n;
    #endif
    float ndl = dot(n, uLight);
    // 정점색 G: 1은 빛만 따르고 0은 늘 그늘이다.
    float lit = smoothstep(uRamp.x, uRamp.y, ndl) * vMask.g;
    #ifdef SOFT_INSIDE
      if (!gl_FrontFacing) lit *= 0.35;
    #endif
    vec3 dark = base * uShade;
    #ifdef SOFT_SHADE_MAP
      dark = texture2D(uShadeMap, vUvSoft).rgb * uColor;
    #endif
    color = mix(dark, base, lit) + base * uGlow * (4.0 * lit * (1.0 - lit));
    float facing = clamp(n.z, 0.0, 1.0);
    vec3 pale = mix(base, vec3(1.0), 0.45);
    #ifdef SOFT_GLOSS
      // 늘어진 머리카락을 가로지르는 윤기. 그려 넣은 가닥의 밝기와 위치에 따라
      // 어긋나게 해 띠처럼 보이지 않는다.
      float luma = dot(texel.rgb, vec3(0.3, 0.6, 0.1));
      float turnA = atan(vP.x, vP.z + 0.02);
      float clump = sin(turnA * 17.0) * 0.5 + sin(turnA * 29.0 + 1.3) * 0.5;
      float fine = sin(turnA * 83.0 + 0.7) * 0.5 + sin(turnA * 131.0) * 0.5;
      float around = n.y - 0.50 + clump * 0.055 + fine * 0.03 + (luma - 0.7) * 0.08;
      // 넓고 옅은 빛에 가닥마다 끊기는 짧고 밝은 선을 더한다.
      float soft = exp(-around * around * 30.0);
      float tight = exp(-around * around * 330.0) * smoothstep(-0.15, 0.75, fine + clump * 0.55);
      float seen = smoothstep(0.15, 0.85, facing) * vMask.b * lit;
      vec3 add = uGloss * seen * (soft * 0.22 * pale + tight * 1.5 * mix(pale, vec3(1.0), 0.6));
      // 흰색까지 남은 만큼만 더해 밝은 머리가 하얗게 날아가지 않는다.
      color += (1.0 - clamp(color, 0.0, 1.0)) * add;
    #endif
    #ifdef SOFT_SHINE
      float glint = dot(n, normalize(uLight + vec3(0.0, 0.25, 0.9)));
      color += uShine * vMask.b * (smoothstep(0.90, 0.985, glint) * pale + 0.25 * smoothstep(0.35, 0.0, abs(n.y + 0.25)) * base);
    #endif
    float edge = 1.0 - facing;
    color += uRim * edge * edge * edge * (0.45 + 0.55 * smoothstep(-0.4, 0.6, ndl)) * pale * vMask.g;
  #endif
  gl_FragColor = vec4(color, texel.a * uOpacity);
  #include <colorspace_fragment>
  #ifdef SOFT_CUT
    gl_FragColor.rgb *= gl_FragColor.a;
  #endif
}`;

const lineVertex =
  head +
  /* glsl */ `
uniform float uWidth, uScale, uUnit;
varying float vFade;
void main() {
  #include <beginnormal_vertex>
` +
  body +
  /* glsl */ `
  // 정점색 R이 선의 굵기를 정한다. 1.6픽셀보다 굵어지지 않고, 한 픽셀보다 가늘면
  // 바탕색 쪽으로 옅어진다.
  float w = uWidth * uScale * vMask.r;
  vFade = clamp(w / uUnit, 0.0, 1.0);
  w = clamp(w, uUnit * 0.7 * min(1.0, vFade * 4.0), uUnit * 1.6);
  eye.xyz += normalize(normalMatrix * objectNormal) * w;
  eye.z -= w * 1.5;
  // 굵기가 0인 정점은 표면에 둔다. 한 삼각형에 0과 1이 섞일 수 있다.
  gl_Position = projectionMatrix * eye;
}`;
const lineFragment = /* glsl */ `
#include <common>
uniform vec3 uColor, uLine;
uniform float uCut;
uniform sampler2D uMap;
varying vec2 vUvSoft;
varying vec3 vMask;
varying float vFade;
void main() {
  if (vFade < 0.02) discard;
  vec4 texel = vec4(1.0);
  #ifdef SOFT_MAP
    texel = texture2D(uMap, vUvSoft);
  #endif
  if (texel.a < uCut) discard;
  vec3 base = texel.rgb * uColor;
  gl_FragColor = vec4(mix(base, base * uLine, 0.35 + 0.65 * vFade), 1.0);
  #include <colorspace_fragment>
}`;

// options의 항목은 재질의 사용자 속성에 soft_를 붙여 적어도 된다.
// kind, shade, rim, gloss, shine, line, width, ramp:[a,b]
export function softMaterial(source, options = {}, bind = new T.Matrix4()) {
  const extra = {};
  for (const [k, v] of Object.entries(source.userData ?? {}))
    if (k.startsWith("soft_")) extra[k.slice(5)] = v;
  const kind = options.kind ?? kindOf(source);
  const look = { ...(kinds[kind] ?? kinds.cloth), ...extra, ...options };
  const map = source.map ?? null,
    shadeMap = source.emissiveMap ?? null;
  const mapMatrix = new T.Matrix3();
  if (map) {
    map.updateMatrix();
    mapMatrix.copy(map.matrix);
    map.anisotropy = 4;
  }
  const cut = source.alphaTest > 0;
  // 반복 배치는 반대쪽 가장자리의 색을 오려 낸 경계로 끌어온다.
  if (map && (cut || source.transparent))
    map.wrapS = map.wrapT = T.ClampToEdgeWrapping;
  const blend = source.transparent === true,
    round = look.round ?? 0;
  const c = look.centre ?? [0, 1.48, 0.0];
  const shared = {
    uColor: { value: (source.color ?? new T.Color(1, 1, 1)).clone() },
    uMap: { value: map },
    uMapMatrix: { value: mapMatrix },
    uCut: { value: source.alphaTest || (blend ? 0.004 : 0) },
  };
  const surface = new T.ShaderMaterial({
    name: source.name,
    vertexShader,
    fragmentShader,
    side: source.side,
    transparent: blend,
    depthWrite: !blend,
    alphaToCoverage: cut,
    ...(cut && {
      blending: T.CustomBlending,
      blendSrc: T.OneFactor,
      blendDst: T.OneMinusSrcAlphaFactor,
    }),
    vertexColors: source.vertexColors,
    defines: {
      ...(map && { SOFT_MAP: "" }),
      ...(cut && map && { SOFT_CUT: "" }),
      ...(shadeMap && { SOFT_SHADE_MAP: "" }),
      ...(look.flat && { SOFT_FLAT: "" }),
      ...(look.gloss && { SOFT_GLOSS: "" }),
      ...(look.shine && { SOFT_SHINE: "" }),
      ...(round && { SOFT_ROUND: "" }),
      ...(kind === "cloth" && { SOFT_INSIDE: "" }),
    },
    uniforms: {
      ...shared,
      uShade: { value: new T.Color(look.shade ?? "#ffffff") },
      uShadeMap: { value: shadeMap },
      uGlow: {
        value: new T.Color(look.glow ?? "#000000").multiplyScalar(
          look.glowPower ?? 0,
        ),
      },
      uRamp: { value: new T.Vector2(...(look.ramp ?? [0, 1])) },
      uRim: { value: look.rim ?? 0 },
      uGloss: { value: look.gloss ?? 0 },
      uShine: { value: look.shine ?? 0 },
      uOpacity: { value: source.opacity ?? 1 },
      uLight: light,
      uBrow: brow,
      uBind: { value: bind },
      uRound: { value: new T.Vector4(...c, round) },
      uRoundY: { value: new T.Vector2(...(look.roundY ?? [1.35, 1.385])) },
    },
  });
  let line = null;
  if (look.width > 0 && !blend && !look.flat)
    line = new T.ShaderMaterial({
      name: source.name + "_line",
      vertexShader: lineVertex,
      fragmentShader: lineFragment,
      side: T.BackSide,
      vertexColors: source.vertexColors,
      defines: map ? { SOFT_MAP: "" } : {},
      uniforms: {
        ...shared,
        uLine: { value: new T.Color(look.line) },
        uWidth: { value: look.width },
        uScale: lineScale,
        uUnit: unit,
      },
    });
  return { surface, line, kind };
}

// 외곽선까지 12번 안에 그린다. 넘치면 손과 목만 보이는 몸 피부의 외곽선을 뺀다.
export function fitBudget(names, options = {}) {
  let draws = 0;
  for (const name of names) {
    const kind = options[name]?.kind ?? byName[name] ?? "cloth";
    draws += kinds[kind].width > 0 ? 2 : 1;
  }
  return draws > 12
    ? { ...options, skin: { width: 0, ...options.skin } }
    : options;
}

// 어두운 눈동자색은 곱하는 그림 위에서 검게 뭉치므로 색조를 지키며 밝기만 올린다.
function lift(color) {
  const most = Math.max(color.r, color.g, color.b);
  if (most > 0 && most < 0.42) color.multiplyScalar(0.42 / most);
}

// root 아래의 재질을 모두 바꾸고 외곽선 메시를 더한다.
export function soften(root, options = {}) {
  root.updateMatrixWorld(true);
  const meshes = [],
    lines = [],
    colours = new Map();
  root.traverse((m) => m.isMesh && meshes.push(m));
  for (const mesh of meshes) {
    const source = mesh.material,
      name = source.name.replace(/\.\d+$/, "");
    const bind = mesh.matrixWorld.clone();
    // 모프 법선은 얼굴 법선을 공 모양으로 굽힌 뒤에 더해져 얼룩이 된다.
    if (
      (options[name]?.round ?? kinds[kindOf(source)]?.round) &&
      mesh.geometry.morphAttributes.normal
    )
      delete mesh.geometry.morphAttributes.normal;
    if (mesh.isSkinnedMesh)
      bind.multiplyMatrices(
        mesh.skeleton.bones[0].matrixWorld,
        mesh.skeleton.boneInverses[0],
      );
    const { surface, line } = softMaterial(source, options[name], bind);
    mesh.material = surface;
    mesh.frustumCulled = false;
    // 오려 낸 가장자리는 뒤에 있는 것을 다 그린 뒤에 섞는다.
    if (surface.transparent || surface.alphaToCoverage) mesh.renderOrder = 1;
    if (!colours.has(name)) colours.set(name, []);
    colours.get(name).push(surface.uniforms.uColor.value);
    if (!line) continue;
    const hull = mesh.isSkinnedMesh
      ? new T.SkinnedMesh(mesh.geometry, line)
      : new T.Mesh(mesh.geometry, line);
    if (mesh.isSkinnedMesh) hull.bind(mesh.skeleton, mesh.bindMatrix);
    hull.position.copy(mesh.position);
    hull.quaternion.copy(mesh.quaternion);
    hull.scale.copy(mesh.scale);
    hull.morphTargetInfluences = mesh.morphTargetInfluences;
    hull.morphTargetDictionary = mesh.morphTargetDictionary;
    hull.frustumCulled = false;
    lines.push(hull);
    mesh.parent.add(hull);
  }
  return {
    meshes,
    lines,
    paint(name, colour) {
      if (name === "hair") {
        brow.value.set(colour);
        for (const c of colours.get("brow") ?? []) c.set(colour);
      }
      for (const c of colours.get(name) ?? []) {
        c.set(colour);
        if (name === "iris") lift(c);
      }
    },
    // GPU 메모리만 비운다. 다시 그리면 three.js가 자동으로 올린다.
    release() {
      for (const m of meshes) {
        m.geometry.dispose();
        for (const u of [
          m.material.uniforms.uMap,
          m.material.uniforms.uShadeMap,
        ])
          u.value?.dispose();
      }
    },
    dispose() {
      this.release();
      for (const m of [...meshes, ...lines]) m.material.dispose();
    },
  };
}
