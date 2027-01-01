import * as T from "three";

const SHAPES = ["build", "bust", "waist", "hips"].flatMap((name) => [
  name + "_min",
  name + "_max",
]);
SHAPES.push("age_young", "age_mature");

// spots 가까이에 있는 옷이 체형과 나이 모프마다 얼마나 움직이는지 기본 형상에서 잰다.
// 손이나 머리카락처럼 옷 위에 놓인 것이 같은 만큼 따라가게 할 때 쓴다.
export function createFollower(meshes) {
  const point = new T.Vector3(),
    move = new T.Vector3();
  return function follow(spots, radius = 0.16) {
    const shifts = new Map();
    for (const mesh of meshes) {
      const { position, skinIndex, skinWeight } = mesh.geometry.attributes,
        targets = Object.entries(mesh.morphTargetDictionary ?? {}).filter(
          ([name]) => SHAPES.includes(name),
        );
      if (!/^gown/.test(mesh.material.name) || !targets.length) continue;
      const { uBind } = mesh.material.uniforms,
        bones = mesh.skeleton.bones,
        onArm = bones.map((bone) =>
          /Arm|Hand|Shoulder|^sleeve/.test(bone.name),
        );
      const near = [];
      for (let i = 0; i < position.count; i++) {
        let arm = 0;
        for (let j = 0; j < 4; j++)
          if (onArm[skinIndex.getComponent(i, j)])
            arm += skinWeight.getComponent(i, j);
        if (arm > 0.3) continue;
        point.fromBufferAttribute(position, i).applyMatrix4(uBind.value);
        const far = Math.min(...spots.map((spot) => spot.distanceTo(point)));
        if (far < radius) near.push([i, Math.exp(-far / 0.02)]);
      }
      for (const [name, index] of targets) {
        const delta = mesh.geometry.morphAttributes.position[index];
        const sum = shifts.get(name) ?? [new T.Vector3(), 0];
        for (const [i, weight] of near) {
          point.set(0, 0, 0).applyMatrix4(uBind.value);
          move.fromBufferAttribute(delta, i).applyMatrix4(uBind.value);
          sum[0].addScaledVector(move.sub(point), weight);
          sum[1] += weight;
        }
        shifts.set(name, sum);
      }
    }
    return [...shifts].map(([name, [total, weight]]) => [
      name,
      total.divideScalar(weight || 1),
    ]);
  };
}
