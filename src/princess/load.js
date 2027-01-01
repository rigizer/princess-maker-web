import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

// 개발 서버는 없는 파일에도 index.html을 200으로 돌려주므로 내용까지 확인한다.
async function get(path, type) {
  const response = await fetch(new URL("models/" + path, document.baseURI), {
    signal: AbortSignal.timeout(45000),
  });
  if (!response.ok) throw new Error(path + " " + response.status);
  return response[type]();
}

export async function loadPrincess() {
  const config = await get("princess.json", "json");
  const buffer = await get(config.model ?? "princess.glb", "arrayBuffer");
  const gltf = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(buffer, "");
  return { scene: gltf.scene, config };
}
