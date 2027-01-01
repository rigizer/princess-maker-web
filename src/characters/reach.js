import * as T from "three";
import { createFollower } from "./follow";
import { placeOf, turnOf } from "./world";

// 손이 치마나 가슴 앞에 머무는 자세에서, 체형과 나이, 팔 길이가 달라져도 손과 옷의
// 간격을 지킨다. 손의 자리를 몸통 뼈에 매어 두고 어깨와 팔꿈치를 그에 맞춰 돌린다.
export function createReach({ meshes, nodes, resolve, arms }) {
  const point = new T.Vector3(),
    move = new T.Vector3(),
    matrix = new T.Matrix4(),
    follow = createFollower(meshes);
  let holds = [];

  // 어깨와 손의 위치를 고정하고 팔꿈치를 다시 놓는다. 손의 방향은 그대로 둔다.
  const shoulder = new T.Vector3(),
    elbow = new T.Vector3(),
    wrist = new T.Vector3(),
    axis = new T.Vector3(),
    side = new T.Vector3(),
    bent = new T.Vector3(),
    hold = new T.Quaternion(),
    parent = new T.Quaternion(),
    swing = new T.Quaternion();
  function swingBy(node, rotation) {
    turnOf(node.parent, parent);
    node.quaternion.premultiply(parent).premultiply(rotation);
    node.quaternion.premultiply(parent.invert());
    node.updateMatrix();
    node.updateWorldMatrix(false, true);
  }
  function bend({ upper, lower, hand, sign }, target, flare) {
    placeOf(upper.bone, shoulder);
    placeOf(lower.bone, elbow);
    placeOf(hand.bone, wrist);
    turnOf(hand.bone, hold);
    const first = elbow.distanceTo(shoulder),
      second = wrist.distanceTo(elbow);
    axis.subVectors(target, shoulder);
    const distance = T.MathUtils.clamp(
      axis.length(),
      Math.abs(first - second) + 1e-3,
      (first + second) * 0.999,
    );
    axis.normalize();
    const along =
      (first * first - second * second + distance * distance) / (2 * distance);
    side.subVectors(elbow, shoulder);
    side.addScaledVector(axis, -side.dot(axis)).normalize();
    side.applyAxisAngle(axis, sign * flare);
    bent
      .copy(axis)
      .multiplyScalar(along)
      .addScaledVector(
        side,
        Math.sqrt(Math.max(0, first * first - along * along)),
      );
    const reached = axis.multiplyScalar(distance).add(shoulder);
    swing.setFromUnitVectors(
      elbow.sub(shoulder).normalize(),
      side.copy(bent).normalize(),
    );
    swingBy(upper.bone, swing);
    placeOf(lower.bone, elbow);
    placeOf(hand.bone, wrist).sub(elbow).normalize();
    swing.setFromUnitVectors(wrist, reached.sub(elbow).normalize());
    swingBy(lower.bone, swing);
    turnOf(lower.bone, parent);
    hand.bone.quaternion.copy(parent.invert().multiply(hold));
    hand.bone.updateMatrix();
    hand.bone.updateWorldMatrix(false, true);
  }

  return {
    // 지금 자세에서 손이 놓인 자리를 기억한다.
    // free에 적힌 손은 옷에 매이지 않고 팔을 따라간다.
    measure(free = {}) {
      const chest =
          resolve("upperChest") ?? resolve("chest") ?? resolve("spine"),
        hips = resolve("hips") ?? chest;
      holds = chest
        ? arms
            .filter(({ side }) => free[side] !== false)
            .map((arm) => {
              const spot = placeOf(arm.hand.bone, new T.Vector3()),
                waist = resolve("spine") ?? chest,
                base =
                  spot.y > placeOf(waist.bone, point).y + 0.05 ? chest : hips;
              matrix
                .copy(base.bone.matrixWorld)
                .invert()
                .premultiply(base.world);
              return { arm, base, spot: spot.applyMatrix4(matrix) };
            })
        : [];
      // 맞잡은 두 손은 함께 움직여야 떨어지지 않는다.
      const joined =
        holds.length === 2 && holds[0].spot.distanceTo(holds[1].spot) < 0.25;
      const both = joined && follow(holds.map(({ spot }) => spot));
      for (const item of holds) item.shifts = both || follow([item.spot]);
    },
    place(weights, flare = 0) {
      for (const { arm, base, spot, shifts } of holds) {
        move.copy(spot);
        for (const [name, shift] of shifts)
          move.addScaledVector(shift, weights[name] ?? 0);
        matrix.copy(base.world).invert().premultiply(base.bone.matrixWorld);
        bend(arm, move.applyMatrix4(matrix), flare);
      }
    },
  };
}
