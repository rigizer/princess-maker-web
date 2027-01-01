import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

// 개발 서버는 없는 파일에도 index.html을 200으로 돌려주므로 내용까지 확인한다.
async function get(path, type, options) {
  const response = await fetch(new URL("models/" + path, document.baseURI), {
    signal: AbortSignal.timeout(45000),
    ...options,
  });
  if (!response.ok) throw new Error(path + " " + response.status);
  return response[type]();
}

export async function loadCharacter(name) {
  const config = await get(name + ".json", "json");
  const buffer = await get(config.model ?? name + ".glb", "arrayBuffer");
  const gltf = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(buffer, "");
  return { scene: gltf.scene, config };
}

// 파일만 받아 브라우저 캐시에 둔다. 모델을 만드는 일은 고른 뒤에 한다.
export async function prefetch(name) {
  const config = await get(name + ".json", "json", { priority: "low" });
  await get(config.model ?? name + ".glb", "arrayBuffer", { priority: "low" });
}
