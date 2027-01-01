import * as T from "three";

// 모든 재질이 같은 두 단계 명암을 쓴다. 카메라는 고정되고 모델이 돌기 때문에
// 시점 공간의 법선만으로 빛과 윤곽광을 계산할 수 있다.
const front = new T.Vector3(-0.38, 0.55, 0.74).normalize();
const up = new T.Vector3(0, 1, 0);
const light = { value: front.clone() };
const rimDirection = { value: new T.Vector3(0.9, 0.28, -0.32).normalize() };

// 빛은 대부분 카메라를 따라오므로 뒷모습도 그늘에 잠기지 않는다. 모델이 돌면
// 그 각도의 1/4만큼 함께 돌고, 뒤에서는 45도 옆에서 비춘다. 한 바퀴를 돌아도
// 끊기는 지점이 없다.
export function turnLight(radians) {
  const yaw =
    0.25 * Math.sin(radians) - (Math.PI / 8) * (1 - Math.cos(radians));
  light.value.copy(front).applyAxisAngle(up, yaw);
}

const vertexShader = /* glsl */ `
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
varying vec3 vToonNormal;
varying vec3 vBind;
varying vec2 vToonUv;
varying vec3 vTint;
uniform mat4 uBind;
uniform mat3 uMapMatrix;
void main() {
  #include <beginnormal_vertex>
  #include <morphnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  vBind = (uBind * vec4(position, 1.0)).xyz;
  #include <skinning_vertex>
  vToonUv = (uMapMatrix * vec3(uv, 1.0)).xy;
  vTint = vec3(1.0);
  #if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
    vTint = color.rgb;
  #endif
  vToonNormal = normalMatrix * objectNormal;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(transformed, 1.0);
}`;

const fragmentShader = /* glsl */ `
#include <common>
uniform vec3 uColor;
uniform vec3 uShadow;
uniform vec3 uWarm;
uniform vec3 uShine;
uniform vec3 uLight;
uniform vec3 uRimDirection;
uniform vec3 uRim;
uniform vec2 uEdge;
uniform float uSteady;
uniform float uCut;
#ifdef TOON_MAP
uniform sampler2D uMap;
#endif
varying vec3 vToonNormal;
varying vec3 vBind;
varying vec2 vToonUv;
varying vec3 vTint;
void main() {
  vec4 texel = vec4(1.0);
  #ifdef TOON_MAP
    texel = texture2D(uMap, vToonUv);
  #endif
  if (texel.a < uCut) discard;
  vec3 base = texel.rgb * vTint * uColor;
  #ifdef TOON_EYE
    vec3 color = base;
  #else
    // 안쪽 면은 법선을 뒤집지 않는다. 뒤쪽 머리와 치마 안감이 그늘로 남는다.
    vec3 n = normalize(vToonNormal);
    float h = mix(dot(n, uLight), 0.6, uSteady);
    float lit = smoothstep(uEdge.x, uEdge.y, h);
    vec3 color = base * mix(uShadow, vec3(1.0), lit);
    color += base * uWarm * (4.0 * lit * (1.0 - lit));
    float facing = max(n.z, 0.0);
    #ifdef TOON_HAIR
      #ifdef TOON_MAP
        // 어두운 머리에서는 텍스처에 그린 광택이 묻히므로 머리색을 띤 빛을 더한다.
        float gloss = smoothstep(0.84, 0.97, texel.g);
        float dark = 1.0 - smoothstep(0.02, 0.45, dot(base, vec3(0.3, 0.6, 0.1)));
        color += gloss * dark * mix(0.35, 1.0, lit)
          * (base * 1.6 + vec3(0.055, 0.045, 0.075));
      #else
        // 텍스처가 없으면 가닥마다 높이와 세기를 달리한 광택을 만든다.
        float strand = sin(vBind.x * 150.0 + vBind.z * 70.0) * 0.5
          + sin(vBind.x * 61.0 - vBind.z * 97.0) * 0.5;
        float middle = 0.47 + strand * 0.045;
        float band = smoothstep(0.085, 0.035, abs(n.y - middle))
          * smoothstep(0.3, 0.75, facing) * smoothstep(-0.75, 0.15, strand);
        color += uShine * band * (0.35 + 0.65 * lit);
      #endif
    #endif
    #if defined(TOON_METAL) && !defined(TOON_MAP)
      float glint = n.y * 0.55 - n.x * 0.3 + facing * 0.35;
      color += uShine * smoothstep(0.6, 0.66, glint);
    #endif
    #ifdef TOON_CLOTH
      color += uShine * smoothstep(0.9, 0.97, dot(n, uLight)) * 0.5;
    #endif
    // 머리 법선은 바깥을 향하게 다듬어져 있어 안쪽 가닥은 n.z가 음수다.
    float rim = smoothstep(0.58, 0.78, 1.0 - facing)
      * smoothstep(-0.3, -0.05, n.z)
      * smoothstep(0.15, 0.5, dot(n, uRimDirection));
    color += uRim * rim * (0.25 + base) * (1.0 - uSteady * 0.7);
  #endif
  gl_FragColor = vec4(color, texel.a);
  #include <colorspace_fragment>
}`;

// 이름별로 밝기, 그림자 색, 명암 경계의 위치만 다르게 준다.
const looks = {
  skin: { shadow: "#f0b6ac", warm: [0.1, 0.01, 0], edge: [-0.12, 0.02] },
  skin_face: {
    shadow: "#f0b6ac",
    warm: [0.08, 0.01, 0],
    edge: [-0.25, -0.1],
    steady: 0.6,
  },
  hair: {
    define: "TOON_HAIR",
    boost: 1.2,
    shadow: "#dcb9b0",
    warm: [0.05, 0.01, 0],
    edge: [-0.02, 0.06],
    rim: 0.55,
  },
  cloth: {
    define: "TOON_CLOTH",
    shadow: "#b49ac4",
    warm: [0.1, 0.01, 0.02],
    edge: [0, 0.08],
  },
  metal: {
    define: "TOON_METAL",
    boost: 1.05,
    shadow: "#d09a80",
    edge: [0.05, 0.12],
    rim: 0.6,
  },
  // 눈썹, 속눈썹, 입술을 그린 면과 홍채는 명암 없이 그대로 보인다.
  face: { define: "TOON_EYE" },
  iris: { define: "TOON_EYE" },
};

export function lookFor(name) {
  if (looks[name]) return name;
  return name.startsWith("gown") ? "cloth" : name === "eyes" ? "iris" : "cloth";
}

// bind는 양자화된 정점을 모델 좌표(m)로 되돌리는 행렬이다.
export function toonMaterial(source, look, bind) {
  const {
    define,
    shadow = "#ffffff",
    warm = [0, 0, 0],
    edge = [0, 0.1],
    steady = 0,
    boost = 1,
    rim = 1,
  } = looks[look];
  const map = source.map ?? source.emissiveMap ?? null;
  const mapMatrix = new T.Matrix3();
  if (map) {
    map.updateMatrix();
    mapMatrix.copy(map.matrix);
  }
  const blend = source.transparent === true;
  const material = new T.ShaderMaterial({
    name: source.name,
    vertexShader,
    fragmentShader,
    side: source.side,
    transparent: blend,
    depthWrite: !blend,
    vertexColors: source.vertexColors,
    defines: { ...(define && { [define]: "" }), ...(map && { TOON_MAP: "" }) },
    uniforms: {
      uColor: { value: source.color?.clone() ?? new T.Color(1, 1, 1) },
      uShadow: { value: new T.Color(shadow) },
      uWarm: { value: new T.Color(...warm) },
      uShine: { value: new T.Color(0.2, 0.19, 0.17) },
      uRim: { value: new T.Color(0.42, 0.24, 0.34).multiplyScalar(rim) },
      uEdge: { value: new T.Vector2(...edge) },
      uSteady: { value: steady },
      uCut: { value: source.alphaTest || (blend ? 0.01 : 0) },
      uLight: light,
      uRimDirection: rimDirection,
      uMap: { value: map },
      uMapMatrix: { value: mapMatrix },
      uBind: { value: bind },
    },
  });
  material.userData.boost = boost;
  return material;
}

// 같은 형상의 뒷면을 법선 방향으로 조금 부풀려 가는 외곽선을 그린다.
export function outlineMaterial(width) {
  return new T.ShaderMaterial({
    name: "outline",
    side: T.BackSide,
    uniforms: { uColor: { value: new T.Color() }, uWidth: width },
    vertexShader: /* glsl */ `
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
uniform float uWidth;
void main() {
  #include <beginnormal_vertex>
  #include <morphnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  #include <skinning_vertex>
  vec4 eye = modelViewMatrix * vec4(transformed, 1.0);
  eye.xyz += normalize(normalMatrix * objectNormal) * uWidth;
  eye.z -= uWidth;
  gl_Position = projectionMatrix * eye;
}`,
    fragmentShader: /* glsl */ `
uniform vec3 uColor;
void main() {
  gl_FragColor = vec4(uColor, 1.0);
  #include <colorspace_fragment>
}`,
  });
}
