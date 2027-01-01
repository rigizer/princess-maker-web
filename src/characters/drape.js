import * as T from "three";
import { createFollower } from "./follow";
import { placeOf, turnOf } from "./world";

// 뒷머리는 머리 뼈에 매달려 있어서, 고개를 기울이거나 나이에 따라 머리 크기가 달라지면
// 등에서 뜨거나 파고든다. 모델을 만들 때 등 위에 놓은 길을 몸통에 맞춰 옮기고, 마디마다
// 그 길을 따라 눕힌다.
export function createDrape({
  meshes,
  nodes,
  resolve,
  chains,
  tip,
  lift = 0.014, // 허리 뒤의 리본을 덮으려고 띄우는 거리
  below = 1.12, // 띄우기 시작하는 높이
}) {
  const chest = resolve("upperChest") ?? resolve("chest"),
    hips = resolve("hips"),
    follow = createFollower(meshes),
    locks =
      chest && hips
        ? chains
            .filter(({ bones }) => /^hair_back/.test(bones[0]))
            .map(({ bones }) => {
              const links = bones.map((name) => nodes.get(name));
              // 기본 형상에서 마디가 놓인 자리
              const path = links.map(({ world }) =>
                new T.Vector3().setFromMatrixPosition(world),
              );
              path.push(tip(links.at(-1).bone, new T.Vector3()));
              // 허리 뒤의 리본을 덮는 끝부분은 조금 더 띄우고, 체형을 따라 밀려나게 한다.
              const shifts = path.map((spot, i) =>
                i > 1 && spot.y < below ? follow([spot], 0.1) : [],
              );
              for (const spot of path) if (spot.y < below) spot.z -= lift;
              // 어릴수록 머리가 커서 끝이 치마까지 내려온다. 그 아래는 치마의 경사를 따른다.
              const end = path.at(-1);
              path.push(new T.Vector3(end.x * 1.1, end.y - 0.12, end.z - 0.05));
              shifts.push(shifts.at(-1));
              return {
                links,
                path,
                shifts,
                laid: path.map(() => new T.Vector3()),
              };
            })
        : [];
  const high = chest && new T.Vector3().setFromMatrixPosition(chest.world).y,
    low = hips && new T.Vector3().setFromMatrixPosition(hips.world).y;
  const upper = new T.Matrix4(),
    lower = new T.Matrix4(),
    at = new T.Vector3(),
    goal = new T.Vector3(),
    from = new T.Vector3(),
    turn = new T.Quaternion(),
    parent = new T.Quaternion();
  const carry = (node, into) =>
    into.copy(node.world).invert().premultiply(node.bone.matrixWorld);

  // 길을 따라 distance만큼 내려간 점. 길보다 긴 머리는 마지막 방향으로 이어진다.
  function along(laid, distance, into) {
    for (let i = 1; i < laid.length; i++) {
      const step = laid[i].distanceTo(laid[i - 1]);
      if (distance <= step || i === laid.length - 1)
        return into.lerpVectors(laid[i - 1], laid[i], distance / step);
      distance -= step;
    }
  }

  return {
    settle(weights) {
      if (!locks.length) return;
      // 길이를 다 줄이기 전에 완전히 풀어야 목덜미에 접힌 자국이 남지 않는다.
      const short = Math.min(1, (weights.hair_short ?? 0) * 1.35);
      carry(chest, upper);
      carry(hips, lower);
      for (const { links, path, shifts, laid } of locks) {
        for (const { bone, posed, bind } of links) {
          bone.quaternion.copy(posed.copy(bind));
          bone.updateMatrix();
        }
        links[0].bone.updateWorldMatrix(false, true);
        placeOf(links[0].bone, laid[0]);
        for (let i = 1; i < path.length; i++) {
          goal.copy(path[i]);
          for (const [name, shift] of shifts[i])
            goal.z += Math.min(0, shift.z * (weights[name] ?? 0));
          at.copy(goal).applyMatrix4(lower);
          laid[i]
            .copy(goal)
            .applyMatrix4(upper)
            .lerp(at, 1 - T.MathUtils.smoothstep(path[i].y, low, high));
        }
        let distance = 0;
        for (const { bone, posed } of links) {
          placeOf(bone, from);
          tip(bone, at).sub(from);
          distance += at.length();
          along(laid, distance, goal).sub(from);
          turn.setFromUnitVectors(at.normalize(), goal.normalize());
          turnOf(bone.parent, parent);
          bone.quaternion
            .premultiply(parent)
            .premultiply(turn)
            .premultiply(parent.invert());
          posed.copy(bone.quaternion);
          bone.updateMatrix();
          bone.updateWorldMatrix(false, true);
        }
        // 짧은 머리는 아래쪽 마디에 묶인 채 위로 올라와 있어서, 마디를 눕힌 만큼 접힌다.
        if (!short) continue;
        for (const { bone, posed, bind } of links) {
          bone.quaternion.slerp(bind, short);
          posed.copy(bone.quaternion);
          bone.updateMatrix();
        }
        links[0].bone.updateWorldMatrix(false, true);
      }
    },
  };
}
