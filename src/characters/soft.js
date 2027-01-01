// 프린세스의 부드러운 삽화풍 명암. 카메라는 고정되고 모델이 돌기 때문에 시점 공간의
// 법선만으로 빛을 계산한다. 모델을 만들 때 쓰는 보기 도구도 이 파일을 그대로 쓴다.
// 모델의 정점색: R 선 굵기, G 가림(1이면 열림), B 광택(얼굴의 눈썹은 0), A 구분값(앞머리, 타이츠, 눈 하이라이트).
import * as T from "three";

// 주광은 왼쪽 위 앞에서 비스듬히 온다. 정면광은 그늘이 생기지 않아 평평해 보인다.
const front = new T.Vector3(-0.52, 0.46, 0.72).normalize(),
  up = new T.Vector3(0, 1, 0);
const light = { value: front.clone() };
const back = { value: new T.Color(1, 1, 1) }; // 무대에서 가져온 역광색
// 앞머리 그림자의 색. 얼굴 피부 재질이 만들어질 때 그 그늘색을 받는다. 얼굴과 머리를 따로
// soften해도(파일이 나뉜 미리보기) 같은 값을 쓴다.
const faceTint = { value: new T.Color("#f9cbc2") };
const backOn = { value: 0 }; // 역광의 세기. 무대색을 정하기 전에는 0이다.
const under = { value: new T.Color("#ffe6dc") }; // 스타킹에 비치는 피부색
export const lineScale = { value: 1 }; // 0이면 외곽선이 사라진다
export const brow = { value: new T.Color(1, 1, 1) }; // 눈썹에 입히는 머리색
const unit = { value: 0.001 }; // 기기 픽셀 하나의 길이(m)
let swing = 0;

// 빛은 대부분 카메라를 따라오고 모델이 돌 때 조금만 흔들린다.
export function turnLight(radians) {
  swing = radians;
  light.value
    .copy(front)
    .applyAxisAngle(
      up,
      0.2 * Math.sin(radians) - 0.2 * (1 - Math.cos(radians)),
    );
}
export function setLight(x, y, z) {
  front.set(x, y, z).normalize();
  turnLight(swing);
}
// 인물 뒤 배경의 밝은 색. 빛 반대쪽 윤곽에 이 색의 테두리 빛이 생긴다.
export function setBackdrop(colour, power = 1) {
  backOn.value = colour == null ? 0 : power;
  if (colour != null) back.value.set(colour);
}
// 배경, 눈썹, 앞머리 그림자, 스타킹의 색은 화면의 캐릭터 하나에만 맞춰져 있다. 여러
// 캐릭터를 오갈 때 지금 값을 기억했다가 되돌리는 함수를 돌려준다.
export function keepColours() {
  const shared = [back, under, brow],
    colours = shared.map(({ value }) => value.clone()),
    power = backOn.value,
    // 얼굴의 그늘색을 그대로 가리키므로 값을 옮겨 적지 않고 대상만 바꾼다.
    tint = faceTint.value;
  return () => {
    shared.forEach(({ value }, i) => value.copy(colours[i]));
    backOn.value = power;
    faceTint.value = tint;
  };
}
export function setPixelSize(metres) {
  unit.value = metres;
}

// shade, shade2: 옅은 그늘과 짙은 그늘에서 바탕색에 곱하는 색. 어둡게만 하지 않고 색상을
// 옮긴다. ramp, ramp2: 각 그늘이 시작하고 끝나는 빛과의 코사인. deep: 그늘에서 바탕색의
// 채도를 올리는 정도. round: 법선을 공 모양으로 굽히는 정도(얼굴 전용).
export const kinds = {
  skin: {
    shade: "#f8c6bc",
    shade2: "#eda3a8",
    ramp: [0.02, 0.3],
    ramp2: [-0.8, -0.1],
    glow: "#ff8f9a",
    glowPower: 0.05,
    rim: 0.14,
    back: 0.7,
    flush: 0.3,
    line: "#a8605f",
    width: 0.0009,
  },
  face: {
    shade: "#f9cbc2",
    shade2: "#f0adb0",
    ramp: [-0.42, 0.3],
    ramp2: [-1.1, -0.5],
    glow: "#ff8f9a",
    glowPower: 0.04,
    rim: 0.05,
    back: 0.35,
    flush: 0.18,
    line: "#a8605f",
    width: 0.0008,
    round: 0.9,
  },
  hair: {
    // auto: 그늘색을 고른 머리색에서 만든다. 금발은 맑게, 은발과 검은 머리는 차갑게 남는다.
    shade: "auto",
    shade2: "auto",
    ramp: [-0.02, 0.3],
    ramp2: [-0.85, -0.15],
    deep: 0,
    rim: 0.1,
    back: 1.4,
    gloss: 0.85,
    ring: [0.37, 0.2],
    // cast: 앞머리 그림자가 밀리는 거리(m). shadow: 세기. fade: 가닥 끝에서 옅어지는 길이(m).
    cast: [0.0035, -0.009],
    shadow: 0.62,
    fade: 0.012,
    line: "#8d5a68",
    width: 0.0009,
  },
  cloth: {
    shade: "#c3bdf2",
    shade2: "#a097e0",
    ramp: [0.0, 0.3],
    ramp2: [-0.8, -0.1],
    deep: 0.55,
    pale: 0.35,
    rim: 0.1,
    back: 1.2,
    sheer: 0.5,
    line: "#77699c",
    width: 0.0009,
  },
  metal: {
    shade: "#d89a6c",
    shade2: "#b8744f",
    ramp: [-0.2, 0.4],
    ramp2: [-0.9, -0.3],
    rim: 0.25,
    back: 0.4,
    shine: 0.55,
    line: "#8a5a35",
    width: 0,
  },
  // 눈과 입은 빛을 받지 않는다. shade는 정점색 G가 낮은 곳(눈꺼풀 그늘)에 곱한다.
  // see: 머리카락 위로 비치는 눈썹의 세기(정점색 B가 0인 삼각형). over: 카메라 쪽으로 당기는 거리.
  flat: {
    flat: true,
    shade: "#c9b3dd",
    line: "#000000",
    width: 0,
    see: 0.5,
    over: 0.04,
  },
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
// 머리색에서 그늘색 둘을 만든다. 색상을 지키며 조금 짙고 진해지고 장밋빛으로 살짝 기운다.
// lean, lean2: 옅은 그늘과 짙은 그늘이 기우는 색(곱하는 값). keep: 바탕색의 채도를 더하는 정도.
export function hairShade(
  colour,
  into = [new T.Color(), new T.Color()],
  lean = [0.95, 0.9, 0.915],
  lean2 = [0.93, 0.885, 0.925],
  keep = 0.3,
) {
  const most = Math.max(colour.r, colour.g, colour.b, 0.02),
    pure = [colour.r / most, colour.g / most, colour.b / most];
  const tint = (keep, r, g, b) => [
    (1 + (pure[0] - 1) * keep) * r,
    (1 + (pure[1] - 1) * keep) * g,
    (1 + (pure[2] - 1) * keep) * b,
  ];
  into[0].setRGB(...tint(keep, ...lean));
  into[1].setRGB(...tint(keep === 0.3 ? 0.2 : keep * (2 / 3), ...lean2)); // 옅은 그늘에 다시 곱하는 비율
  return into;
}
// 머리색에서 윤기색을 만든다. 색상은 그대로, 더 밝고 조금 더 진하다. 어두운 머리일수록
// 흰색에서 멀리 둔다. lift: 밝히는 정도, rich: 채도를 올리는 정도.
export function hairLight(
  colour,
  lift = 0.6,
  rich = 0.25,
  into = new T.Color(),
) {
  const most = Math.max(colour.r, colour.g, colour.b, 0.02),
    level = most + (1 - most) * lift * (0.45 + 0.55 * most);
  const one = (v) =>
    level * (1 - (1 - Math.pow(v / most, 1 + rich)) * (1 - 0.55 * lift * most));
  return into.setRGB(one(colour.r), one(colour.g), one(colour.b));
}
export const kindOf = (m) =>
  m.userData?.soft_kind ?? byName[m.name.replace(/\.\d+$/, "")] ?? "cloth";

// 머리 윤기 띠의 기본 모양. 모델에 띠 그림이 없을 때 쓴다. 가로는 머리 둘레, 세로는 띠의
// 두께 방향이고 가닥 묶음마다 위아래로 뾰족한 이가 난다.
let band = null;
function defaultBand() {
  if (band) return band;
  const w = 256,
    h = 32,
    data = new Uint8Array(w * h);
  let seed = 7;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let x = 0; x < w;) {
    const n = 5 + Math.floor(random() * 9),
      core = random() < 0.15 ? 0 : 0.16 + random() * 0.2,
      top = 0.15 + random() * 0.4,
      low = 0.1 + random() * 0.35,
      skew = 0.3 + random() * 0.4;
    for (let i = 0; i < n && x < w; i++, x++) {
      const s = (i + 0.5) / n,
        tent = s < skew ? s / skew : (1 - s) / (1 - skew);
      for (let y = 0; y < h; y++) {
        const t = 1 - (2 * (y + 0.5)) / h, // 위가 +1
          reach = core + (t > 0 ? top : low) * tent * (core > 0 ? 1 : 0.5);
        data[y * w + x] =
          255 * Math.min(1, Math.max(0, (reach - Math.abs(t)) * 9));
      }
    }
  }
  band = new T.DataTexture(data, w, h, T.RedFormat);
  band.wrapS = T.RepeatWrapping;
  band.magFilter = band.minFilter = T.LinearFilter;
  band.needsUpdate = true;
  return band;
}

const head = /* glsl */ `
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#if defined(USE_COLOR_ALPHA)
  #define MASK color
#elif defined(USE_COLOR)
  #define MASK vec4(color, 1.0)
#else
  #define MASK vec4(1.0)
#endif
varying vec2 vUvSoft;
varying vec4 vMask;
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
uniform vec2 uEye; // 반짝임이 미끄러지는 거리(m), 눈동자 깊이(UV)
uniform float uOver; // 머리카락 위로 비치는 눈썹을 카메라 쪽으로 당기는 거리(m)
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
  #ifdef SOFT_EYE
    // 고개를 돌리면 반짝임은 눈 앞에 뜬 것처럼, 눈동자 무늬는 안쪽에 있는 것처럼 어긋난다.
    vec3 turned = normalize(vN);
    eye.xy += (1.0 - vMask.a) * uEye.x * turned.xy;
    vUvSoft += vMask.a * uEye.y * vec2(turned.x, -turned.y);
  #endif
  #ifdef SOFT_OVER
    eye.z += uOver;
  #endif
  gl_Position = projectionMatrix * eye;
}`;

const fragmentShader = /* glsl */ `
#include <common>
uniform vec3 uColor, uShade, uShade2, uGlow, uLight, uBrow, uBack, uUnder, uCentre, uTip, uLight2;
uniform vec4 uLustre; // 윤기색의 비중, 둘레의 조각 수, 가장자리의 부드러움, 어두운 머리에서 낮추는 정도
uniform vec4 uRamp, uRing;
uniform float uRim, uBackRim, uBackOn, uPale, uGloss, uShine, uCut, uOpacity, uOcc, uDeep, uBias, uFlush, uSheer, uLid, uTips;
uniform sampler2D uMap, uShadeMap, uRingMap;
varying vec2 vUvSoft;
varying vec4 vMask;
varying vec3 vN, vP;
void main() {
  vec4 texel = vec4(1.0);
  #ifdef SOFT_MAP
    texel = texture2D(uMap, vUvSoft);
  #endif
  float bias = texel.a;
  #ifdef SOFT_OPAQUE
    texel.a = 1.0;
  #endif
  #ifdef SOFT_CUT
    // 경계를 한 픽셀 폭으로 좁혀 MSAA로 다듬는다. 투명한 캔버스에서도 밝은 테두리가
    // 생기지 않게 색에 알파를 곱해 섞으므로, 덮는 비율과 곱해 제값이 되는 제곱근을 쓴다.
    texel.a = clamp((texel.a - uCut) / max(fwidth(texel.a), 1e-4) + 0.5, 0.0, 1.0);
    texel.a = sqrt(texel.a);
  #endif
  if (texel.a < 0.004) discard;
  vec3 base = texel.rgb * uColor;
  #ifdef SOFT_TIP
    // 불투명한 머리 그림의 알파는 끝 색의 자리다(1 = 머리색, 0 = 끝 색). 끝 색은 머리색과 따로 고른다.
    base = mix(texel.rgb * uTip, base, mix(1.0, bias, uTips));
  #endif
  #ifdef SOFT_FLAT
    // 정점색 B가 0이면 머리색을 입는다. 눈썹이 얼굴 텍스처와 드로우콜을 함께 쓴다.
    base *= mix(uBrow, vec3(1.0), vMask.b);
    // 정점색 G가 낮은 곳은 눈꺼풀 그늘이다. A가 0인 반짝임에는 그늘이 지지 않는다.
    base *= mix(vec3(1.0), mix(uShade, vec3(1.0), max(vMask.g, 1.0 - vMask.a)), uLid);
  #endif
  vec3 color = base;
  #ifndef SOFT_FLAT
    vec3 n = normalize(vN);
    #ifdef DOUBLE_SIDED
      if (!gl_FrontFacing) n = -n;
    #endif
    float ndl = dot(n, uLight);
    // 정점색 G는 가려진 정도다. 곱하지 않고 빛에서 빼므로 그늘의 경계가 또렷하게 남는다.
    float reach = ndl - (1.0 - vMask.g) * uOcc;
    vec3 tint = uShade, tint2 = uShade2;
    #ifdef SOFT_PALE
      // 흰 천은 그늘에서도 희게 남는다. 스타킹은 더 옅게 두고 빛도 조금 더 받는다.
      float keep = uPale * smoothstep(0.55, 0.9, min(base.r, min(base.g, base.b)));
      #ifdef SOFT_SHEER
        keep = min(1.0, keep + 0.45 * uPale * (1.0 - vMask.a));
        reach += 0.3 * (1.0 - vMask.a);
      #endif
      tint = mix(tint, vec3(1.0), keep);
      tint2 = mix(tint2, vec3(1.0), keep);
    #endif
    vec3 dark = base * tint;
    #ifdef SOFT_SHADE_MAP
      vec4 painted = texture2D(uShadeMap, vUvSoft);
      dark = painted.rgb * uColor;
      bias = painted.a;
    #else
      // 그늘은 바탕색의 색상을 지키며 짙어진다. 흰 천은 그대로 두고 색 있는 천만 진해진다.
      dark *= mix(vec3(1.0), base / max(max(base.r, base.g), max(base.b, 0.02)), uDeep);
    #endif
    #ifdef SOFT_BIAS
      // 주름의 골은 일찍 그늘지고 마루는 늦게까지 밝다.
      reach += (bias - 0.5) * uBias;
    #endif
    #ifdef SOFT_INSIDE
      if (!gl_FrontFacing) reach -= 0.7;
    #endif
    float lit = smoothstep(uRamp.x, uRamp.y, reach);
    float lit2 = smoothstep(uRamp.z, uRamp.w, reach);
    color = mix(mix(dark * tint2, dark, lit2), base, lit) + base * uGlow * (4.0 * lit * (1.0 - lit));
    float facing = clamp(n.z, 0.0, 1.0);
    float edge = 1.0 - facing;
    vec3 pale = mix(base, vec3(1.0), 0.45);
    #ifdef SOFT_FLUSH
      // 피부는 가장자리로 갈수록 붉고 짙어진다.
      color = mix(color, color * uShade, uFlush * edge * edge);
    #endif
    #ifdef SOFT_SHEER
      // 스타킹: 정면은 피부가 비쳐 따뜻하고 가장자리는 천이 겹쳐 짙다.
      float thin = (1.0 - vMask.a) * uSheer;
      color = mix(color, color * uUnder, thin * facing * facing);
      color = mix(color, color * mix(uShade, vec3(1.0), 0.45), thin * edge * edge);
    #endif
    #ifdef SOFT_GLOSS
      // 윤기 띠. 화면에서 본 법선의 기울기가 띠의 높이를, 머리 둘레의 각도가 띠 그림의
      // 가로 위치를 정한다. 고개를 돌려도 띠는 제자리에 있고 이만 가닥을 따라 움직인다.
      float across = (n.y - uRing.x) / uRing.y;
      vec3 from = vP - uCentre;
      float shape = texture2D(uRingMap, vec2(atan(from.x, from.z) * 0.1591549 + 0.5, 0.5 - 0.5 * across)).r * step(abs(across), 1.0);
      float seen = smoothstep(0.12, 0.6, facing) * vMask.b * (0.3 + 0.7 * lit);
      float sheen = exp(-across * across * 0.6) * uRing.z;
      // 어두운 머리에서는 띠가 흰 줄로 뜨지 않도록 머리색 쪽으로 당긴다.
      float bright = max(base.r, max(base.g, base.b));
      #ifdef SOFT_LUSTRE
        // 머리색에서 만든 윤기색으로 섞는다(흰 빛을 더하지 않는다). 띠는 둘레를 따라 양끝이
        // 가늘어지는 초승달 조각으로 끊기고, 조각마다 높이와 길이가 조금씩 다르다.
        // 띠는 머리를 한 바퀴 도는 하나의 호다. 위 가장자리는 부드럽고 아래 가장자리는
        // 가닥을 따라 길이와 굵기가 제각각인 가는 줄기로 갈라진다. 좁은 틈이 드물게 난다.
        float turn = atan(from.x, from.z) * 0.1591549 + 0.5;
        float a1 = turn * uLustre.y, a2 = turn * uLustre.y * 2.37 + 0.31, a3 = turn * uLustre.y * 0.23 + 0.11;
        float h1 = fract(sin(floor(a1) * 12.9898 + 4.1) * 43758.5453), h2 = fract(sin(floor(a2) * 78.233 + 1.7) * 43758.5453), h3 = fract(sin(floor(a3) * 39.346 + 9.2) * 43758.5453);
        float t1 = 1.0 - pow(abs(fract(a1) * 2.0 - 1.0), 1.6), t2 = 1.0 - pow(abs(fract(a2) * 2.0 - 1.0), 1.6);
        float reachDown = max(h1 * h1 * t1, 0.55 * h2 * t2) * (0.45 + 0.55 * h3);
        float low = -0.12 - 0.85 * reachDown;
        float moon = smoothstep(low, low + 0.1 + 0.3 * uLustre.z, across) * (1.0 - smoothstep(0.15, 0.95, across));
        moon *= 1.0 - step(h3, 0.14) * (1.0 - smoothstep(0.0, 0.45, abs(fract(a3) * 2.0 - 1.0))) * 0.85;
        shape = mix(shape, moon, step(0.5, uLustre.y));
        float take = uGloss * seen * (shape + sheen) * mix(1.0, 0.35 + 0.65 * bright, uLustre.w);
        color = mix(color, max(color, uLight2), clamp(take * uLustre.x, 0.0, 1.0));
        color += (1.0 - clamp(color, 0.0, 1.0)) * take * (1.0 - uLustre.x) * (0.55 + 0.45 * bright) * mix(pale, vec3(1.0), 0.55 * bright);
      #else
      color += (1.0 - clamp(color, 0.0, 1.0)) * uGloss * seen * (0.55 + 0.45 * bright) * (shape * mix(pale, vec3(1.0), 0.55 * bright) + sheen * pale);
      #endif
    #endif
    #ifdef SOFT_SHINE
      float glint = dot(n, normalize(uLight + vec3(0.0, 0.25, 0.9)));
      color += uShine * vMask.b * (smoothstep(0.90, 0.985, glint) * pale + 0.25 * smoothstep(0.35, 0.0, abs(n.y + 0.25)) * base);
    #endif
    // 온몸의 옅은 테두리 빛에 무대색 역광을 더한다. 역광은 주광 반대쪽 윤곽과 위를 보는
    // 윤곽(정수리, 어깨)에 생기고, 무대색을 정하지 않으면(setBackdrop) 꺼져 있다.
    color += uRim * edge * edge * edge * (0.45 + 0.55 * smoothstep(-0.4, 0.6, ndl)) * pale * vMask.g;
    vec2 away = normalize(vec2(-uLight.x, 0.35));
    float side = max(smoothstep(0.05, 0.6, dot(n.xy, away)), 0.7 * smoothstep(0.15, 0.7, n.y));
    float behind = smoothstep(0.36, 0.6, edge) * side * smoothstep(0.3, 0.8, vMask.g);
    color = mix(color, mix(color, vec3(1.0), 0.5) * uBack + color * 0.3, min(1.0, uBackRim * uBackOn * behind));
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
varying vec4 vMask;
varying float vFade;
void main() {
  if (vFade < 0.02) discard;
  vec4 texel = vec4(1.0);
  #ifdef SOFT_MAP
    texel = texture2D(uMap, vUvSoft);
  #endif
  #ifdef SOFT_CUT
    if (texel.a < uCut) discard;
  #endif
  vec3 base = texel.rgb * uColor;
  gl_FragColor = vec4(mix(base, base * uLine, 0.35 + 0.65 * vFade), 1.0);
  #include <colorspace_fragment>
}`;

// 앞머리 그림자. 앞머리를 빛 반대쪽으로 조금 옮겨 한 번 더 그리되, 얼굴 피부가 스텐실에
// 표시해 둔 픽셀에만 그늘색을 곱한다.
const castVertex =
  head +
  /* glsl */ `
uniform vec2 uCast;
attribute float aTip;
varying float vTip;
void main() {
  #include <beginnormal_vertex>
` +
  body +
  /* glsl */ `
  vTip = aTip;
  eye.xy += uCast;
  gl_Position = projectionMatrix * eye;
}`;
const castFragment = /* glsl */ `
#include <common>
uniform vec3 uShade;
uniform float uCut, uPower;
uniform sampler2D uMap;
varying vec2 vUvSoft;
varying vec4 vMask;
varying float vTip;
void main() {
  // 그림자는 얼굴 그늘색을 옅게 곱한다. 가닥 끝으로 갈수록 옅어져 아래 경계가 부드럽다.
  float power = uPower * (0.12 + 0.88 * smoothstep(0.0, 1.0, vTip));
  #ifdef SOFT_MAP
    float a = texture2D(uMap, vUvSoft).a;
    if (a < uCut) discard;
    if (uCut > 0.0) power *= smoothstep(uCut, uCut + 0.35, a);
  #endif
  gl_FragColor = vec4(mix(vec3(1.0), uShade, power), 1.0);
  #include <colorspace_fragment>
}`;

// options의 항목은 재질의 사용자 속성에 soft_를 붙여 적어도 된다.
// kind, shade, shade2, ramp:[a,b], ramp2:[a,b], occ, deep, bias, rim, back, gloss, ring:[a,b],
// shine, flush, sheer, cast:[x,y], slide, depth, line, width
export function softMaterial(source, options = {}, bind = new T.Matrix4()) {
  const extra = {};
  for (const [k, v] of Object.entries(source.userData ?? {}))
    if (k.startsWith("soft_")) extra[k.slice(5)] = v;
  const kind = options.kind ?? kindOf(source);
  const look = { ...(kinds[kind] ?? kinds.cloth), ...extra, ...options };
  const map = source.map ?? null,
    shadeMap = source.emissiveMap ?? null,
    ringMap = look.gloss ? (look.ringMap ?? source.aoMap ?? null) : null;
  const mapMatrix = new T.Matrix3();
  if (map) {
    map.updateMatrix();
    mapMatrix.copy(map.matrix);
    map.anisotropy = 4;
  }
  if (ringMap) {
    ringMap.wrapS = T.RepeatWrapping;
    ringMap.wrapT = T.ClampToEdgeWrapping;
    // 둘레가 이어지는 뒤통수에서 밉맵이 줄을 만든다.
    ringMap.generateMipmaps = false;
    ringMap.minFilter = T.LinearFilter;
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
  const auto = look.shade === "auto";
  const shade = new T.Color(auto ? "#ffffff" : (look.shade ?? "#ffffff")),
    shade2 = new T.Color(
      auto || look.shade2 === "auto"
        ? shade
        : (look.shade2 ?? look.shade ?? "#ffffff"),
    );
  // 짙은 그늘은 옅은 그늘에 다시 곱하는 비율로 넘긴다. 그늘 그림이 있어도 같이 쓴다.
  const deeper = new T.Color(
    Math.min(1, shade2.r / Math.max(shade.r, 0.01)),
    Math.min(1, shade2.g / Math.max(shade.g, 0.01)),
    Math.min(1, shade2.b / Math.max(shade.b, 0.01)),
  );
  // 피부의 auto는 주황으로 타지 않게 장밋빛으로 기울인다. lean, lean2, keep으로 바꿀 수 있다.
  const skinny = kind === "skin" || kind === "face";
  const lean = look.lean ?? (skinny ? [0.95, 0.85, 0.88] : undefined),
    lean2 = look.lean2 ?? (skinny ? [0.93, 0.84, 0.9] : undefined),
    keep = look.keep ?? (skinny ? 0.1 : undefined);
  if (auto) hairShade(shared.uColor.value, [shade, deeper], lean, lean2, keep);
  const tips = look.tip != null && map && !cut && !blend && !look.flat;
  const ramp2 = look.ramp2 ?? [-2, -1.5];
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
      ...(!cut && !blend && { SOFT_OPAQUE: "" }),
      ...(shadeMap && { SOFT_SHADE_MAP: "" }),
      ...(look.bias &&
        (shadeMap || (map && !cut && !blend && !tips)) && { SOFT_BIAS: "" }),
      ...(tips && { SOFT_TIP: "" }),
      ...(look.flat && { SOFT_FLAT: "" }),
      ...(look.gloss && { SOFT_GLOSS: "" }),
      ...(look.gloss &&
        (look.lustre || look.crescents || look.calm) && { SOFT_LUSTRE: "" }),
      ...(look.shine && { SOFT_SHINE: "" }),
      ...(look.flush && { SOFT_FLUSH: "" }),
      ...(look.pale && { SOFT_PALE: "" }),
      ...(look.sheer && source.vertexColors && { SOFT_SHEER: "" }),
      ...(look.flat && (look.slide || look.depth) && { SOFT_EYE: "" }),
      ...(round && { SOFT_ROUND: "" }),
      ...(kind === "cloth" && { SOFT_INSIDE: "" }),
    },
    uniforms: {
      ...shared,
      uShade: { value: shade },
      uShade2: { value: deeper },
      uShadeMap: { value: shadeMap },
      uLight2: { value: hairLight(shared.uColor.value, look.lift, look.rich) },
      uLustre: {
        value: new T.Vector4(
          look.lustre ?? 0,
          look.crescents ?? 0,
          look.feather ?? 0.6,
          look.calm ?? 0,
        ),
      },
      uRingMap: { value: look.gloss ? (ringMap ?? defaultBand()) : null },
      uGlow: {
        value: new T.Color(look.glow ?? "#000000").multiplyScalar(
          look.glowPower ?? 0,
        ),
      },
      uRamp: {
        value: new T.Vector4(...(look.ramp ?? [0, 1]), ...ramp2),
      },
      uRing: {
        value: new T.Vector4(
          ...(look.ring ?? [0.43, 0.15]),
          look.sheen ?? 0.12,
          0,
        ),
      },
      uOcc: { value: look.occ ?? 2 },
      uDeep: { value: look.deep ?? 0 },
      uBias: { value: look.bias ?? 0 },
      uLid: { value: look.lid ?? 1 },
      uTip: { value: new T.Color(look.tip ?? "#ffffff") },
      uTips: { value: look.tips ?? 1 },
      uOver: { value: 0 },
      uFlush: { value: look.flush ?? 0 },
      uSheer: { value: look.sheer ?? 0 },
      uRim: { value: look.rim ?? 0 },
      uBackRim: { value: look.back ?? 0 },
      uGloss: { value: look.gloss ?? 0 },
      uShine: { value: look.shine ?? 0 },
      uOpacity: { value: source.opacity ?? 1 },
      uEye: { value: new T.Vector2(look.slide ?? 0, look.depth ?? 0) },
      uCentre: { value: new T.Vector3(...c) },
      uLight: light,
      uBrow: brow,
      uBack: back,
      uBackOn: backOn,
      uPale: { value: look.pale ?? 0 },
      uUnder: under,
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
      defines: { ...(map && { SOFT_MAP: "" }), ...(cut && { SOFT_CUT: "" }) },
      uniforms: {
        ...shared,
        uLine: { value: new T.Color(look.line) },
        uWidth: { value: look.width },
        uScale: lineScale,
        uUnit: unit,
      },
    });
  return { surface, line, kind, look, shared };
}

// 외곽선과 앞머리 그림자까지 13번 안에 그린다. 넘치면 손과 목만 보이는 몸 피부의
// 외곽선을 뺀다.
export function fitBudget(names, options = {}) {
  let draws = 0;
  for (const name of names) {
    const kind = options[name]?.kind ?? byName[name] ?? "cloth",
      look = { ...kinds[kind], ...options[name] };
    draws +=
      (look.width > 0 ? 2 : 1) +
      (look.cast ? 1 : 0) +
      (look.see && (name === "face" || name === "brow") ? 1 : 0);
  }
  return draws > 14
    ? { ...options, skin: { width: 0, ...options.skin } }
    : options;
}

// 어두운 눈동자색은 곱하는 그림 위에서 검게 뭉치므로 색조를 지키며 밝기만 올린다.
function lift(color) {
  const most = Math.max(color.r, color.g, color.b);
  if (most > 0 && most < 0.42) color.multiplyScalar(0.42 / most);
}

// 정점색의 한 채널이 세 꼭짓점 모두 0인 삼각형(A: 앞머리, B: 눈썹)을 색인의 앞쪽으로
// 모으고 그 개수를 돌려준다.
function gather(geometry, channel) {
  const colour = geometry.attributes.color,
    index = geometry.index;
  if (!index || !colour || colour.itemSize <= channel) return 0;
  const a = index.array,
    first = [],
    rest = [];
  for (let i = 0; i < a.length; i += 3)
    (colour.getComponent(a[i], channel) < 0.5 &&
    colour.getComponent(a[i + 1], channel) < 0.5 &&
    colour.getComponent(a[i + 2], channel) < 0.5
      ? first
      : rest
    ).push(a[i], a[i + 1], a[i + 2]);
  if (first.length) {
    a.set(first);
    a.set(rest, first.length);
    index.needsUpdate = true;
  }
  return first.length;
}

// 앞머리 삼각형(색인의 앞쪽 count개)을 이어진 가닥으로 묶고, 정점마다 제 가닥의 끝에서
// 얼마나 올라와 있는지(0 = 끝, 1 = length 이상)를 aTip에 적는다. 그림자가 끝에서 옅어진다.
function tipFade(geometry, count, bind, length) {
  const position = geometry.attributes.position,
    index = geometry.index.array,
    fade = new Float32Array(position.count).fill(1);
  if (!(length > 0)) {
    geometry.setAttribute("aTip", new T.BufferAttribute(fade, 1));
    return;
  }
  const point = new T.Vector3(),
    key = new Map(),
    parent = [],
    height = [],
    of = new Int32Array(count);
  const find = (a) => {
    while (parent[a] !== a) a = parent[a] = parent[parent[a]];
    return a;
  };
  for (let i = 0; i < count; i++) {
    point.fromBufferAttribute(position, index[i]).applyMatrix4(bind);
    const k = `${Math.round(point.x * 2e4)},${Math.round(point.y * 2e4)},${Math.round(point.z * 2e4)}`;
    if (!key.has(k)) {
      key.set(k, parent.length);
      parent.push(parent.length);
      height.push(point.y);
    }
    of[i] = key.get(k);
  }
  for (let i = 0; i < count; i += 3)
    for (const j of [1, 2]) {
      const a = find(of[i]),
        b = find(of[i + j]);
      if (a !== b) parent[b] = a;
    }
  const low = new Map();
  for (let p = 0; p < parent.length; p++) {
    const r = find(p);
    low.set(r, Math.min(low.get(r) ?? Infinity, height[p]));
  }
  for (let i = 0; i < count; i++)
    fade[index[i]] = Math.min(
      1,
      (height[of[i]] - low.get(find(of[i]))) / length,
    );
  geometry.setAttribute("aTip", new T.BufferAttribute(fade, 1));
}

// 골격과 모프를 함께 쓰는 겹 메시를 만든다.
function twin(mesh, material) {
  const copy = mesh.isSkinnedMesh
    ? new T.SkinnedMesh(mesh.geometry, material)
    : new T.Mesh(mesh.geometry, material);
  if (mesh.isSkinnedMesh) copy.bind(mesh.skeleton, mesh.bindMatrix);
  copy.position.copy(mesh.position);
  copy.quaternion.copy(mesh.quaternion);
  copy.scale.copy(mesh.scale);
  copy.morphTargetInfluences = mesh.morphTargetInfluences;
  copy.morphTargetDictionary = mesh.morphTargetDictionary;
  copy.frustumCulled = false;
  return copy;
}

// root 아래의 재질을 모두 바꾸고 외곽선 메시와 앞머리 그림자를 더한다.
export function soften(root, options = {}) {
  root.updateMatrixWorld(true);
  const meshes = [],
    lines = [],
    casts = [],
    overs = [],
    autos = [],
    lustres = [],
    tipped = [],
    colours = new Map(),
    pending = [];
  let faceShade = null;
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
    const { surface, line, kind, look, shared } = softMaterial(
      source,
      options[name],
      bind,
    );
    mesh.material = surface;
    mesh.frustumCulled = false;
    // 오려 낸 가장자리는 뒤에 있는 것을 다 그린 뒤에 섞는다.
    if (surface.transparent || surface.alphaToCoverage) mesh.renderOrder = 1;
    if (kind === "face") {
      // 얼굴 피부를 가장 먼저 그리며 스텐실에 표시한다. 앞머리 그림자가 이 표시만 따른다.
      mesh.renderOrder = -2;
      surface.stencilWrite = true;
      surface.stencilRef = 1;
      surface.stencilZPass = T.ReplaceStencilOp;
      faceShade = surface.uniforms.uShade.value;
      faceTint.value = faceShade;
    }
    if (!colours.has(name)) colours.set(name, []);
    colours.get(name).push(surface.uniforms.uColor.value);
    if (look.cast) pending.push({ mesh, look, shared, bind });
    if (look.shade === "auto")
      autos.push({
        name,
        u: surface.uniforms,
        lean: [
          look.lean ??
            (kind === "skin" || kind === "face"
              ? [0.95, 0.85, 0.88]
              : undefined),
          look.lean2 ??
            (kind === "skin" || kind === "face"
              ? [0.93, 0.84, 0.9]
              : undefined),
          look.keep ?? (kind === "skin" || kind === "face" ? 0.1 : undefined),
        ],
      });
    if (surface.defines.SOFT_LUSTRE !== undefined)
      lustres.push({ u: surface.uniforms.uLight2.value, look });
    if (surface.defines.SOFT_TIP !== undefined)
      tipped.push(surface.uniforms.uTip.value);
    // 눈썹(정점색 B가 0)은 머리카락을 다 그린 뒤 카메라 쪽으로 당겨 한 번 더 옅게 그린다.
    if (look.flat && look.see > 0) {
      const count = gather(mesh.geometry, 2);
      if (count) {
        const material = surface.clone();
        material.name = surface.name + "_over";
        material.uniforms = {
          ...surface.uniforms,
          uOpacity: { value: surface.uniforms.uOpacity.value * look.see },
          uOver: { value: look.over ?? 0.04 },
        };
        material.defines = { ...surface.defines, SOFT_OVER: "" };
        material.transparent = true;
        material.depthWrite = false;
        mesh.geometry.clearGroups();
        mesh.geometry.addGroup(0, count, 0);
        const over = twin(mesh, [material]);
        over.renderOrder = 3;
        overs.push(over);
        mesh.parent.add(over);
      }
    }
    if (!line) continue;
    const hull = twin(mesh, line);
    lines.push(hull);
    mesh.parent.add(hull);
  }
  for (const { mesh, look, shared, bind } of pending) {
    const count = gather(mesh.geometry, 3);
    if (!count) continue;
    tipFade(mesh.geometry, count, bind, look.fade ?? 0);
    const material = new T.ShaderMaterial({
      name: mesh.material.name + "_cast",
      vertexShader: castVertex,
      fragmentShader: castFragment,
      side: mesh.material.side,
      vertexColors: mesh.material.vertexColors,
      depthWrite: false,
      // 불투명 목록에 두어야 머리카락보다 먼저 그려진다. 섞는 식은 그대로 적용된다.
      transparent: false,
      blending: T.CustomBlending,
      blendSrc: T.ZeroFactor,
      blendDst: T.SrcColorFactor,
      blendSrcAlpha: T.ZeroFactor,
      blendDstAlpha: T.OneFactor,
      // 겹친 앞머리가 같은 픽셀을 두 번 어둡게 하지 않도록 지나간 자리의 값을 올린다.
      stencilWrite: true,
      stencilRef: 1,
      stencilFunc: T.EqualStencilFunc,
      stencilZPass: T.IncrementStencilOp,
      defines: shared.uMap.value ? { SOFT_MAP: "" } : {},
      uniforms: {
        ...shared,
        uShade: faceTint,
        uPower: { value: look.shadow ?? 0.5 },
        uCast: { value: new T.Vector2(...look.cast) },
      },
    });
    mesh.geometry.clearGroups();
    mesh.geometry.addGroup(0, count, 0);
    const shadow = twin(mesh, [material]);
    shadow.renderOrder = -1;
    // 스텐실이 없는 캔버스에서는 얼굴 밖까지 어두워지므로 그리지 않는다.
    shadow.onBeforeRender = (renderer) => {
      if (renderer.getContext().getContextAttributes().stencil) return;
      material.colorWrite = false;
      shadow.visible = false;
    };
    casts.push(shadow);
    mesh.parent.add(shadow);
  }
  return {
    meshes,
    lines,
    casts,
    overs,
    paint(name, colour) {
      if (name === "tip") {
        for (const c of tipped) c.set(colour);
        return;
      }
      if (name === "hair") {
        const c = new T.Color(colour);
        for (const a of autos)
          if (a.name === "hair")
            hairShade(c, [a.u.uShade.value, a.u.uShade2.value], ...a.lean);
        for (const l of lustres) hairLight(c, l.look.lift, l.look.rich, l.u);
        brow.value.set(colour);
        for (const c of colours.get("brow") ?? []) c.set(colour);
      }
      // 스타킹에는 피부색이 절반쯤 비친다.
      if (name === "skin")
        under.value.set(colour).lerp(new T.Color(1, 1, 1), 0.5);
      for (const c of colours.get(name) ?? []) {
        c.set(colour);
        if (name === "iris") lift(c);
      }
      if (name !== "hair")
        for (const a of autos)
          if (a.name === name)
            hairShade(
              new T.Color(colour),
              [a.u.uShade.value, a.u.uShade2.value],
              ...a.lean,
            );
    },
    textures() {
      const all = new Set();
      for (const { material } of meshes)
        for (const name of ["uMap", "uShadeMap", "uRingMap"])
          if (material.uniforms[name].value)
            all.add(material.uniforms[name].value);
      return [...all];
    },
    // GPU 메모리만 비운다. 다시 그리면 three.js가 자동으로 올린다.
    release() {
      for (const m of meshes) m.geometry.dispose();
      for (const texture of this.textures()) texture.dispose();
    },
    dispose() {
      this.release();
      for (const m of [...meshes, ...lines]) m.material.dispose();
      for (const m of [...casts, ...overs]) m.material[0].dispose();
    },
  };
}
