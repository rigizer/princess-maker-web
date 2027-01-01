import * as T from "three";

// Extend the unlit material so painted and plain parts share the same tones.
// The light stays fixed to the view while the character turns.
function viewShaded(options, key, { attributes = "", vertex = "", fragment }) {
  const material = new T.MeshBasicMaterial({
    side: T.DoubleSide,
    ...options,
  });
  material.onBeforeCompile = (shader) => {
    const varyings = `varying vec3 vNormalView;\nvarying vec3 vPoint;\n`;
    shader.vertexShader =
      varyings +
      attributes +
      shader.vertexShader.replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
        vNormalView = normalMatrix * normal;
        vPoint = position;
        ${vertex}`,
      );
    shader.fragmentShader =
      varyings +
      attributes.replace(/^attribute.*$/gm, "") +
      shader.fragmentShader.replace(
        "#include <color_fragment>",
        `#include <color_fragment>
        vec3 n = normalize(vNormalView) * (gl_FrontFacing ? 1.0 : -1.0);
        ${fragment}`,
      );
  };
  material.customProgramCacheKey = () => key;
  return material;
}

// Two soft shadow steps, plus a narrow contact shadow on the neck below the jaw.
export function skinMaterial(options) {
  return viewShaded(options, "skin", {
    fragment: `
      #ifdef USE_MAP
        // Ease small bumps so the painted features stay readable.
        n = normalize(mix(n, vec3(0.0, 0.0, 1.0), 0.3));
      #endif
      float lit = dot(n, normalize(vec3(-0.42, 0.34, 0.84)));
      vec3 shade = mix(vec3(0.66, 0.43, 0.46), vec3(0.87, 0.7, 0.7), smoothstep(-0.22, 0.14, lit));
      shade = mix(shade, vec3(1.0), smoothstep(0.2, 0.56, lit));
      #ifndef USE_MAP
        float jaw = smoothstep(1.55, 1.62, vPoint.y) * (1.0 - smoothstep(1.98, 2.2, vPoint.y));
        shade *= mix(vec3(1.0), vec3(0.68, 0.45, 0.48), jaw);
      #endif
      diffuseColor.rgb *= shade;`,
  });
}

// A highlight perpendicular to each strand, interrupted between locks.
export function hairMaterial(options) {
  return viewShaded(options, "hair", {
    attributes: `attribute vec4 strand;\nvarying vec3 vStrand;\nvarying float vPhase;\n`,
    vertex: `vStrand = (modelViewMatrix * vec4(strand.xyz, 0.0)).xyz; vPhase = strand.w;`,
    fragment: `
      float across = vMapUv.x * 9.0 + vPhase;
      vec3 along = normalize(vStrand + n * (0.1 * sin(vPhase * 1.7) + 0.05 * sin(across * 2.3)));
      float aligned = dot(along, normalize(vec3(-0.3, 0.62, 1.0)));
      float gloss = pow(max(0.0, 1.0 - aligned * aligned), 70.0);
      gloss *= smoothstep(0.1, 0.95, 0.5 + 0.5 * sin(across)) * smoothstep(-0.2, 0.7, sin(vPhase * 3.1));
      gloss *= smoothstep(0.15, 0.75, n.z);
      float form = 0.72 + 0.28 * smoothstep(-0.3, 0.7, dot(n, normalize(vec3(-0.42, 0.4, 0.8))));
      diffuseColor.rgb *= form;
      diffuseColor.rgb += gloss * (diffuseColor.rgb * 1.3 + vec3(0.085, 0.06, 0.078));`,
  });
}
