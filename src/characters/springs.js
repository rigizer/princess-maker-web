import * as T from "three";

// 뼈 끝의 처짐을 감쇠 진동의 해로 계산한다. 30fps와 120fps에서 같은 모양으로
// 흔들리고, 모델 공간에서 풀기 때문에 회전 버튼으로 각도가 튀어도 터지지 않는다.
const groups = {
  hair: { frequency: 1.5, damping: 0.32, limit: 14, inward: 3, breeze: 0.05 },
  // 등에 기댄 긴 뒷머리는 좌우로 쓸리고 몸 쪽으로는 거의 들어가지 않는다.
  back: {
    frequency: 1.05,
    damping: 0.4,
    limit: 9,
    inward: 0.3,
    breeze: 0.012,
    facing: [0, 0, -1],
  },
  side: {
    frequency: 1.6,
    damping: 0.36,
    limit: 9,
    inward: 0.5,
    breeze: 0.025,
    facing: [0, 0, 1],
  },
  // 앞머리는 눈을 가리거나 이마를 파고들지 않을 만큼만 떨린다.
  fringe: { frequency: 2.8, damping: 0.4, limit: 2.5, inward: 0, breeze: 0.01 },
  // 머리 양옆에서 따로 늘어지는 묶은 머리
  tail: { frequency: 1.25, damping: 0.34, limit: 11, inward: 1, breeze: 0.035 },
  // 어깨 앞으로 넘긴 굵은 머리는 무겁게, 조금만 흔들린다.
  braid: {
    frequency: 0.95,
    damping: 0.5,
    limit: 5,
    inward: 0.3,
    breeze: 0.008,
    facing: [0, 0, 1],
  },
  ribbon: { frequency: 1.7, damping: 0.3, limit: 16, inward: 1, breeze: 0.06 },
  skirt: { frequency: 1.15, damping: 0.42, limit: 9, inward: 2, breeze: 0.03 },
  sleeve: { frequency: 1.9, damping: 0.45, limit: 9, inward: 3, breeze: 0.03 },
  cape: {
    frequency: 0.9,
    damping: 0.45,
    limit: 8,
    inward: 0.3,
    breeze: 0.02,
    facing: [0, 0, -1],
  },
};
const MAX_TURN = 7; // rad/s. 빠른 드래그에서 머리가 뒤집히지 않는 한도

// 머리 사슬은 이름에 적힌 부위(hair_back1)에 따라 흔들리는 정도가 다르다.
const groupOf = (name) => {
  const [, group, part] = /^(hair|skirt|sleeve|cape)_([a-z]*)/.exec(name) ?? [];
  return group === "hair" && part in groups ? part : group;
};
// outfit은 옷이 몸에 파고들지 않도록 정한 사슬이다. 마디마다 maxAngleDeg를 넘지 않는다.
export function findChains(bones, config, outfit = []) {
  const given = config?.chains ?? config;
  const pattern = /^(hair|skirt|sleeve|cape)_/;
  const limits = new Map(
    outfit.map(({ bones, maxAngleDeg }) => [bones[0], maxAngleDeg]),
  );
  if (Array.isArray(given)) {
    const known = new Set(given.flatMap((chain) => chain.bones));
    return [
      ...given,
      ...outfit.filter((chain) => !chain.bones.some((name) => known.has(name))),
    ].map((chain) => ({
      ...chain,
      group: chain.group ?? groupOf(chain.bones[0]),
      limits: limits.get(chain.bones[0]),
    }));
  }
  const chains = [];
  for (const [name, bone] of bones) {
    const group = pattern.exec(name)?.[1];
    if (!group || pattern.exec(bone.parent?.name)?.[1] === group) continue;
    const names = [];
    for (
      let next = bone;
      next;
      next = next.children.find((child) => child.isBone)
    )
      names.push(next.name);
    chains.push({ group: groupOf(name), bones: names });
  }
  return chains;
}

// joint: { bone, rest, toParent, direction, length, tail } (모델 공간의 기본 자세)
export function createSprings(chains, describe) {
  const joints = [],
    settings = [];
  for (const chain of chains) {
    const base = groups[chain.group];
    if (!base) continue;
    const group = { ...base, ...chain };
    chain.bones.forEach((name, depth) => {
      if (!describe(name)) return;
      settings.push({
        name,
        // 끝으로 갈수록 늦게 따라와 물결처럼 이어진다.
        omega: 2 * Math.PI * group.frequency * 0.9 ** depth,
        damping: group.damping,
        lean: Math.tan(
          (Math.min(group.limit, group.limits?.[depth] ?? Infinity) * Math.PI) /
            180,
        ),
        press: Math.tan((group.inward * Math.PI) / 180),
        facing: group.facing,
        narrow: /^(back|side)$/.test(chain.group),
        breeze: group.breeze,
        phase: (settings.length + 1) * 1.7,
      });
    });
  }
  // 체형이나 자세가 바뀌면 마디의 기본 방향과 길이를 다시 잰다.
  function measure() {
    settings.forEach((setting, i) => {
      const joint = describe(setting.name),
        outward = setting.facing
          ? new T.Vector3(...setting.facing)
          : new T.Vector3(joint.tail.x, 0, joint.tail.z);
      if (outward.lengthSq() < 1e-6) outward.set(0, 0, -1);
      joints[i] = { ...joint, outward: outward.normalize() };
      setting.limit = joint.length * setting.lean;
      setting.inward = joint.length * setting.press;
    });
  }
  measure();
  const offset = new Float32Array(settings.length * 3),
    speed = new Float32Array(settings.length * 3);
  const axis = new T.Vector3(),
    bend = new T.Vector3(),
    turn = new T.Quaternion();
  let angular = 0,
    hold = 1;

  function pose(i) {
    const { bone, rest, toParent, direction, length } = joints[i];
    bend.fromArray(offset, i * 3);
    const size = bend.length();
    if (size < 1e-6) {
      bone.quaternion.copy(rest);
      return;
    }
    axis.crossVectors(direction, bend).normalize().applyQuaternion(toParent);
    bone.quaternion
      .copy(rest)
      .premultiply(turn.setFromAxisAngle(axis, Math.atan(size / length)));
  }

  return {
    count: settings.length,
    // 짧은 머리는 어깨 바로 위에서 끝나므로 옆으로 쓸리는 폭을 줄인다. short는 0에서 1.
    trim(short) {
      hold = 1 - 0.75 * short;
    },
    measure() {
      measure();
      for (let i = 0; i < joints.length; i++) pose(i);
    },
    reset() {
      offset.fill(0);
      speed.fill(0);
      angular = 0;
      for (let i = 0; i < joints.length; i++) pose(i);
    },
    // turned: 지난 프레임 이후 모델이 돈 각도(rad). 움직임이 남으면 true.
    step(dt, turned, time, breezy) {
      const wanted = Math.max(-MAX_TURN, Math.min(MAX_TURN, turned / dt));
      const before = angular;
      angular += (wanted - angular) * (1 - Math.exp(-dt * 30));
      if (Math.abs(angular) < 1e-4) angular = 0;
      const jolt = angular - before,
        brake = Math.exp(-dt * 13);
      let moving = angular !== 0;
      for (let i = 0; i < joints.length; i++) {
        const { tail, outward, direction, length } = joints[i];
        const s = settings[i],
          k = s.omega * s.omega,
          rate = s.damping * s.omega,
          wave = s.omega * Math.sqrt(1 - s.damping * s.damping);
        const decay = Math.exp(-rate * dt),
          cos = Math.cos(wave * dt),
          sin = Math.sin(wave * dt) / wave;
        const gust = breezy
          ? s.breeze * length * k * Math.sin(time * 1.1 + s.phase)
          : 0;
        const at = i * 3;
        // 각속도가 바뀌면 끝이 접선 반대로 밀리고, 도는 동안에는 바깥으로 뜬다.
        speed[at] -= jolt * tail.z * 0.6;
        speed[at + 2] += jolt * tail.x * 0.6;
        const push = angular * angular * 0.25;
        for (let j = 0; j < 3; j++) {
          const force =
            j === 1
              ? 0
              : push * (j ? tail.z : tail.x) +
                gust * (j ? outward.z : outward.x);
          const still = force / k,
            x = offset[at + j] - still,
            v = speed[at + j];
          offset[at + j] = still + decay * (x * cos + (v + rate * x) * sin);
          speed[at + j] = decay * (v * cos - (rate * v + k * x) * sin);
        }
        bend.fromArray(offset, at);
        bend.addScaledVector(direction, -bend.dot(direction));
        const depth = bend.dot(outward);
        if (depth < -s.inward) bend.addScaledVector(outward, -s.inward - depth);
        const size = bend.length(),
          limit = s.narrow ? s.limit * hold : s.limit;
        if (size > limit) {
          bend.multiplyScalar(limit / size);
          speed[at] *= brake;
          speed[at + 1] *= brake;
          speed[at + 2] *= brake;
        }
        bend.toArray(offset, at);
        if (
          size > length * 2e-4 ||
          Math.abs(speed[at]) + Math.abs(speed[at + 2]) > 1e-3
        )
          moving = true;
        pose(i);
      }
      return moving;
    },
  };
}
