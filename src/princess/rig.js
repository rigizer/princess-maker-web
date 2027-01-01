import * as T from "three";
import { atAge, fields, isMinor, styles } from "../customization";
import { lookFor, outlineMaterial, toonMaterial, turnLight } from "./toon";
import { createSprings, findChains } from "./springs";

const defaults = Object.fromEntries(
  Object.entries({
    ...Object.fromEntries(Object.entries(fields).map(([k, v]) => [k, v[2]])),
    ...styles.find((style) => style.id === 4).values,
  }),
);
const tints = {
  skin: "skin",
  skin_face: "skin",
  iris: "eyes",
  hair: "hair",
  gown_main: "dress",
};
const outlined = ["skin", "skin_face", "hair", "gown_main"];
// 표정별 모프. closes에 있는 모프는 눈까지 감으므로 깜빡임을 겹치지 않는다.
const expressions = {
  normal: {},
  wink: { blink_L: 1, smile: 0.7 },
  smile: { joy: 1 },
  closes: ["joy"],
};
const sides = { left: 1, right: -1 };
// 나이별 등신. 모델 파일은 18세 비율로 만든다.
const heads = { 13: 5.8, 18: 6.35, 30: 6.8 };
const OUTLINE = 1.15; // CSS 픽셀

// 기본값에서 0, 슬라이더 양 끝에서 -1과 1이 된다.
export function signed(key, value) {
  const [min, max] = fields[key],
    middle = defaults[key];
  return value < middle
    ? (value - middle) / (middle - min)
    : (value - middle) / (max - middle);
}

export function createRig({ scene, config }) {
  const root = new T.Group(),
    bones = new Map(),
    meshes = [],
    skeletons = new Set();
  root.add(scene);
  root.updateMatrixWorld(true);
  scene.traverse((node) => {
    if (node.isBone) bones.set(node.name, node);
    if (node.isMesh) meshes.push(node);
    if (node.isSkinnedMesh) skeletons.add(node.skeleton);
  });
  const bone = (name) => bones.get(config.bones?.[name] ?? name);
  for (const name of ["head", "leftUpperArm", "leftHand", "rightHand"])
    if (!bone(name)) throw new Error("bone " + name);

  // 재질과 외곽선
  const width = { value: 0.001 },
    paints = [],
    outlines = [],
    morphs = new Map(),
    box = new T.Box3(),
    bounds = new T.Box3();
  for (const mesh of meshes) {
    const source = mesh.material,
      name = source.name || mesh.name;
    pruneMorphs(mesh);
    const bind = mesh.matrixWorld.clone();
    if (mesh.isSkinnedMesh)
      bind.multiplyMatrices(
        mesh.skeleton.bones[0].matrixWorld,
        mesh.skeleton.boneInverses[0],
      );
    mesh.material = toonMaterial(source, lookFor(name), bind);
    source.dispose();
    mesh.frustumCulled = false;
    if (source.transparent) mesh.renderOrder = 1;
    // computeBoundingBox()는 모프 변화량까지 더하므로 기본 형상만 따로 잰다.
    bounds.union(
      box
        .setFromBufferAttribute(mesh.geometry.attributes.position)
        .applyMatrix4(bind),
    );
    const key = { ...tints, ...config.tints }[name];
    let edge;
    if ((config.outline ?? outlined).includes(name) && !source.transparent) {
      edge = mesh.isSkinnedMesh
        ? new T.SkinnedMesh(mesh.geometry, outlineMaterial(width))
        : new T.Mesh(mesh.geometry, outlineMaterial(width));
      edge.name = name + "_outline";
      edge.frustumCulled = false;
      if (mesh.isSkinnedMesh) edge.bind(mesh.skeleton, mesh.bindMatrix);
      edge.morphTargetInfluences = mesh.morphTargetInfluences;
      edge.morphTargetDictionary = mesh.morphTargetDictionary;
      outlines.push(edge);
    }
    paints.push({ key, name, mesh, edge });
    for (const [morph, index] of Object.entries(
      mesh.morphTargetDictionary ?? {},
    )) {
      if (!morphs.has(morph)) morphs.set(morph, []);
      morphs.get(morph).push([mesh.morphTargetInfluences, index]);
    }
  }
  // "A__B" 모프는 A와 B가 겹칠 때의 모양을 바로잡으며 두 값의 곱을 쓴다.
  const weights = {},
    fixes = [...morphs.keys()]
      .filter((name) => name.includes("__"))
      .map((name) => [name, ...name.split("__")]);
  function correct() {
    for (let i = 0; i < fixes.length; i++) {
      const [name, first, second] = fixes[i];
      setMorph(name, (weights[first] ?? 0) * (weights[second] ?? 0));
    }
  }
  for (const { mesh, edge } of paints) if (edge) mesh.parent.add(edge);
  function setMorph(name, value) {
    weights[name] = value;
    const targets = morphs.get(name);
    if (!targets) return;
    for (let i = 0; i < targets.length; i++)
      targets[i][0][targets[i][1]] = value;
  }

  // 뼈마다 부모 좌표로 옮기는 회전을 저장해 자세를 모델 축으로 지정한다.
  const nodes = new Map();
  for (const [name, node] of bones) {
    const toParent = node.parent
      .getWorldQuaternion(new T.Quaternion())
      .invert();
    nodes.set(name, {
      bone: node,
      toParent,
      bind: node.quaternion.clone(),
      posed: node.quaternion.clone(),
      position: node.position.clone(),
    });
  }
  const resolve = (name) => nodes.get(bone(name)?.name);
  const q = new T.Quaternion(),
    a = new T.Vector3(),
    b = new T.Vector3(),
    euler = new T.Euler();
  function rotate(node, rotation) {
    q.copy(node.toParent).multiply(rotation);
    q.multiply(node.toParent.clone().invert());
    node.posed.premultiply(q);
  }
  // pose는 모델 축을 기준으로 부모에 더해지는 회전으로, 각도 3개(도)나 쿼터니언
  // 4개로 적는다. poses는 뼈의 부모 좌표 쿼터니언을 그대로 적는다.
  const ready = config.pose ? null : config.poses?.[config.recommendedPose],
    pose = config.pose ?? ready;
  for (const [name, turn] of Object.entries(pose ?? {})) {
    const node = resolve(name);
    if (!node) continue;
    if (ready) node.posed.set(...turn);
    else if (turn.length === 4) rotate(node, new T.Quaternion(...turn));
    else {
      euler.set(...turn.map(T.MathUtils.degToRad), "YXZ");
      rotate(node, new T.Quaternion().setFromEuler(euler));
    }
  }
  // 자세가 없는 T·A 포즈 파일이면 팔을 몸 옆으로 내린다.
  const arms = {};
  for (const [side, sign] of Object.entries(sides)) {
    const upper = resolve(side + "UpperArm"),
      lower = resolve(side + "LowerArm"),
      hand = resolve(side + "Hand");
    arms[side] = { upper, lower, hand, sign };
    if (pose) continue;
    upper.bone.getWorldPosition(a);
    hand.bone.getWorldPosition(b).sub(a);
    const angle = Math.atan2(-b.y, b.x * sign),
      drop = T.MathUtils.degToRad(66) - angle;
    if (drop > 0.1)
      rotate(
        upper,
        new T.Quaternion().setFromAxisAngle(a.set(0, 0, 1), -sign * drop),
      );
    rotate(lower, new T.Quaternion().setFromAxisAngle(a.set(1, 0, 0), -0.2));
  }
  for (const node of nodes.values()) node.bone.quaternion.copy(node.posed);
  root.updateMatrixWorld(true);
  const rest = { head: bone("head").getWorldPosition(new T.Vector3()).y };
  // 두 손을 몸 앞에 모은 자세는 팔 길이나 체형이 달라져도 손의 자리를 지킨다.
  let joined = true;
  for (const arm of Object.values(arms)) {
    arm.touch = arm.hand.bone.getWorldPosition(new T.Vector3());
    joined &&= Math.abs(arm.touch.x) < 0.16;
  }

  // 길이는 스키닝 역행렬에 곱한다. 자식 뼈로 비균등 배율이 내려가지 않는다.
  const inverses = new Map();
  for (const skeleton of skeletons)
    inverses.set(
      skeleton,
      skeleton.boneInverses.map((m) => m.clone()),
    );
  const stretch = new T.Matrix4();
  function lengthen(node, next, amount) {
    const d = a.copy(next.position).normalize(),
      k = amount - 1;
    stretch.set(
      1 + k * d.x * d.x,
      k * d.x * d.y,
      k * d.x * d.z,
      0,
      k * d.y * d.x,
      1 + k * d.y * d.y,
      k * d.y * d.z,
      0,
      k * d.z * d.x,
      k * d.z * d.y,
      1 + k * d.z * d.z,
      0,
      0,
      0,
      0,
      1,
    );
    for (const child of node.bone.children) {
      const original = nodes.get(child.name)?.position;
      if (original) child.position.copy(original).applyMatrix4(stretch);
    }
    for (const [skeleton, original] of inverses) {
      const index = skeleton.bones.indexOf(node.bone);
      if (index >= 0)
        skeleton.boneInverses[index].multiplyMatrices(stretch, original[index]);
    }
  }

  // 어깨와 손의 위치를 고정하고 팔꿈치를 다시 놓는다. 손의 방향은 그대로 둔다.
  const shoulder = new T.Vector3(),
    elbow = new T.Vector3(),
    wrist = new T.Vector3(),
    axis = new T.Vector3(),
    side = new T.Vector3(),
    hold = new T.Quaternion(),
    parent = new T.Quaternion(),
    swing = new T.Quaternion();
  function swingBy(node, rotation) {
    node.parent.getWorldQuaternion(parent);
    node.quaternion.premultiply(parent).premultiply(rotation);
    node.quaternion.premultiply(parent.invert());
    node.updateMatrix();
    node.updateWorldMatrix(false, true);
  }
  function place({ upper, lower, hand }, target) {
    upper.bone.getWorldPosition(shoulder);
    lower.bone.getWorldPosition(elbow);
    hand.bone.getWorldPosition(wrist);
    hand.bone.getWorldQuaternion(hold);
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
    const bent = new T.Vector3()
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
    lower.bone.getWorldPosition(elbow);
    hand.bone.getWorldPosition(wrist).sub(elbow).normalize();
    swing.setFromUnitVectors(wrist, reached.sub(elbow).normalize());
    swingBy(lower.bone, swing);
    lower.bone.getWorldQuaternion(parent);
    hand.bone.quaternion.copy(parent.invert().multiply(hold));
    hand.bone.updateMatrix();
    hand.bone.updateWorldMatrix(false, true);
  }

  const chains = findChains(bones, config.springs);
  const springs = createSprings(chains, (name) => {
    const node = nodes.get(name);
    if (!node) return null;
    const head = node.bone.getWorldPosition(new T.Vector3()),
      next = node.bone.children.find((child) => child.isBone);
    const tail = new T.Vector3();
    if (next) next.getWorldPosition(tail);
    else {
      node.bone.parent.getWorldPosition(tail);
      tail.subVectors(head, tail).setLength(0.07).add(head);
    }
    const direction = tail.clone().sub(head),
      length = direction.length() || 0.05;
    return {
      bone: node.bone,
      rest: node.posed,
      toParent: node.bone.parent
        .getWorldQuaternion(new T.Quaternion())
        .invert(),
      direction: direction.normalize(),
      length,
      tail,
    };
  });

  const idle = [
    "spine",
    "upperChest",
    "chest",
    "neck",
    "head",
    "leftShoulder",
    "rightShoulder",
  ]
    .map((name) => [name, resolve(name)])
    .filter(([, node]) => node)
    .map(([name, { bone, posed }]) => {
      const toParent = bone.parent
        .getWorldQuaternion(new T.Quaternion())
        .invert();
      return {
        bone,
        posed,
        pitch: new T.Vector3(1, 0, 0).applyQuaternion(toParent),
        roll: new T.Vector3(0, 0, 1).applyQuaternion(toParent),
        // [호흡에 따른 앞뒤, 좌우 기울기, 느린 좌우 흔들림] 단위는 도
        amount: {
          spine: [-0.35, 0, 0.25],
          chest: [-0.35, 0, 0],
          upperChest: [-0.7, 0, 0],
          neck: [0.55, 0, 0.2],
          head: [0.6, 0, 0.75],
          leftShoulder: [0, 0.8, 0],
          rightShoulder: [0, -0.8, 0],
        }[name].map(T.MathUtils.degToRad),
      };
    });
  // 움직이지 않는 뼈는 매 프레임 행렬을 다시 만들지 않는다.
  const moving = new Set(idle.map(({ bone }) => bone));
  for (const name of bones.keys())
    if (/^(hair|skirt)_/.test(name)) moving.add(bones.get(name));
  for (const chain of chains)
    for (const name of chain.bones) moving.add(bones.get(name));
  root.traverse((node) => {
    if (node !== root && !moving.has(node)) node.matrixAutoUpdate = false;
  });

  const frame = { top: 0, hands: 0, half: 0 };
  const wanted = { smile: 0, joy: 0, blink_L: 0, blink_R: 0 },
    actual = { ...wanted },
    moods = { ...expressions, ...config.expressions };
  const faceMorphs = Object.keys(actual);
  let fresh = true,
    still = false,
    clock = 0,
    lastTurn = 0,
    blinkAt = 1.8,
    blinkTwice = false;

  const color = new T.Color(),
    white = new T.Color("#ffe9e4");
  // 외곽선은 재질의 색을 어둡고 따뜻하게 물들인 색이다.
  const inks = {
    skin: new T.Color(0.21, 0.07, 0.1),
    hair: new T.Color("#85565a"),
    other: new T.Color("#6a4058"),
  };
  for (const { mesh } of paints)
    mesh.material.uniforms.uColor.value.multiplyScalar(
      mesh.material.userData.boost,
    );
  function paint(settings) {
    for (const { key, mesh, edge } of paints) {
      const { uColor, uShine } = mesh.material.uniforms;
      if (key) {
        color.set(settings[key]);
        uColor.value.copy(color).multiplyScalar(mesh.material.userData.boost);
        if (key === "hair" || key === "dress")
          uShine.value
            .copy(color)
            .lerp(white, 0.45)
            .multiplyScalar(key === "hair" ? 0.5 : 0.16);
      } else color.copy(uColor.value);
      if (edge)
        edge.material.uniforms.uColor.value
          .copy(color)
          .multiply(inks[key] ?? inks.other);
    }
  }

  // 모델 파일이 변형 없이 서는 키와 파일 안의 높이. 둘의 비만큼 전체를 키운다.
  const figure = config.figure ?? {},
    base = figure.crown ?? config.height ?? 1.72,
    natural = figure.figurePerCm ? base / figure.figurePerCm / 100 : base,
    headGrowth = figure.headHeightExponent ?? 0.3;
  const ageable = morphs.has("age_young") && morphs.has("age_mature"),
    column = (key) =>
      figure.table &&
      Object.fromEntries(
        Object.entries(figure.table).map(([age, row]) => [age, row[key]]),
      ),
    ratio = column("heads") ?? heads,
    limbs = column("arm") ?? { 18: 1 },
    { heights } = styles.find((style) => style.id === 4);

  function apply(settings) {
    paint(settings);
    const { age } = settings;
    setMorph("age_young", T.MathUtils.clamp((18 - age) / 5, 0, 1));
    setMorph("age_mature", T.MathUtils.clamp((age - 18) / 12, 0, 1));
    // 18세 미만에서는 가슴과 엉덩이 설정을 적용하지 않는다.
    if (isMinor(settings))
      settings = { ...settings, bust: defaults.bust, hips: defaults.hips };
    for (const key of ["build", "bust", "waist", "hips"]) {
      const value = signed(key, settings[key]);
      setMorph(key + "_min", Math.max(0, -value));
      setMorph(key + "_max", Math.max(0, value));
    }
    const jaw = signed("face", settings.face);
    setMorph("jaw_min", Math.max(0, -jaw));
    setMorph("jaw_max", Math.max(0, jaw));
    const length = signed("length", settings.length);
    setMorph("hair_short", Math.max(0, -length));
    setMorph("hair_long", Math.max(0, length));

    // 추천 키에서는 나이에 맞는 등신이 되고, 키를 바꾸면 머리는 그보다 적게 따라간다.
    // 나머지는 몸이 맡아 전체 키를 정확히 맞춘다.
    const height = settings.height / 100,
      suggested = ageable ? atAge(heights, age) / 100 : natural,
      handScale = (natural / base) * (height / natural) ** headGrowth,
      headScale =
        (suggested / base) *
        (height / suggested) ** headGrowth *
        (ageable ? ratio[18] / atAge(ratio, age) : 1);
    const body = (height - (base - rest.head) * headScale) / rest.head;
    scene.scale.setScalar(body);
    bone("head").scale.setScalar(headScale / body);
    const gain = figure.armGain ?? 1,
      reach =
        (1 + (settings.arm / defaults.arm - 1) * gain) *
        (ageable ? atAge(limbs, age) : 1);
    const spread = joined
      ? 0
      : T.MathUtils.degToRad(
          Math.max(0, signed("hips", settings.hips)) * 3 +
            Math.max(0, signed("build", settings.build)) * 2,
        );
    for (const { upper, lower, hand, sign } of Object.values(arms)) {
      lower.bone.quaternion.copy(lower.posed);
      hand.bone.quaternion.copy(hand.posed);
      q.copy(upper.toParent);
      a.set(0, 0, 1).applyQuaternion(q);
      upper.bone.quaternion
        .copy(upper.posed)
        .premultiply(q.setFromAxisAngle(a, sign * spread));
      lengthen(upper, lower, reach);
      lengthen(lower, hand, reach);
      hand.bone.scale.setScalar(handScale / body);
    }
    root.traverse((node) => {
      if (node !== root) node.updateMatrix();
    });
    const turn = root.rotation.y;
    root.rotation.y = 0;
    root.updateMatrixWorld(true);
    if (joined) {
      // 허리둘레가 달라지면 손도 옷 표면을 따라 앞뒤로 움직인다.
      const push =
        (signed("waist", settings.waist) + signed("build", settings.build)) *
        0.014;
      for (const arm of Object.values(arms)) {
        b.copy(arm.touch).multiplyScalar(body);
        b.z += push * body;
        place(arm, b);
      }
    }
    frame.top =
      bone("head").getWorldPosition(a).y +
      (bounds.max.y - rest.head) * headScale;
    frame.hands = Infinity;
    frame.half = 0;
    for (const { hand, lower } of Object.values(arms)) {
      lower.bone.getWorldPosition(a);
      frame.half = Math.max(frame.half, Math.abs(a.x) + 0.06);
      hand.bone.getWorldPosition(a);
      frame.hands = Math.min(frame.hands, a.y - 0.19 * handScale);
      frame.half = Math.max(frame.half, Math.abs(a.x) + 0.1);
    }
    root.rotation.y = turn;

    const mood = moods[fields.mood[settings.mood]] ?? {};
    for (const name of faceMorphs) wanted[name] = mood[name] ?? 0;
  }

  function face(dt, blink) {
    let changing = false;
    const ease = fresh || still ? 1 : 1 - Math.exp(-dt * 16);
    for (let i = 0; i < faceMorphs.length; i++) {
      const name = faceMorphs[i],
        gap = wanted[name] - actual[name];
      actual[name] =
        Math.abs(gap) < 0.004 ? wanted[name] : actual[name] + gap * ease;
      if (actual[name] !== wanted[name]) changing = true;
    }
    fresh = false;
    let shut = 0;
    for (let i = 0; i < moods.closes.length; i++)
      shut += actual[moods.closes[i]] ?? 0;
    const open = Math.max(0, 1 - shut);
    setMorph("smile", actual.smile);
    setMorph("joy", actual.joy);
    // 윙크로 감은 눈은 깜빡임보다 항상 더 감겨 있으므로 다시 뜨지 않는다.
    setMorph("blink_L", eyelid(actual.blink_L, blink) * open);
    setMorph("blink_R", eyelid(actual.blink_R, blink) * open);
    correct();
    return changing;
  }
  const eyelid = (expression, blink) => Math.max(expression, blink);

  function blinking() {
    const t = clock - blinkAt;
    if (t < 0) return 0;
    if (t < 0.07) return t / 0.07;
    if (t < 0.11) return 1;
    if (t < 0.24) return 1 - (t - 0.11) / 0.13;
    blinkTwice = !blinkTwice && Math.random() < 0.18;
    blinkAt = clock + (blinkTwice ? 0.09 : 2.4 + Math.random() * 3.6);
    return 0;
  }

  function breathe() {
    const breath = still ? 0 : Math.sin((clock * 2 * Math.PI) / 4.4),
      sway = still ? 0 : Math.sin((clock * 2 * Math.PI) / 7.3);
    for (let i = 0; i < idle.length; i++) {
      const { bone, posed, pitch, roll, amount } = idle[i];
      bone.quaternion
        .copy(posed)
        .premultiply(q.setFromAxisAngle(pitch, amount[0] * breath))
        .premultiply(
          q.setFromAxisAngle(roll, amount[1] * breath + amount[2] * sway),
        );
    }
  }

  return {
    object: root,
    ageable,
    apply,
    // 기본 확대에서 왕관부터 손끝까지를 조작부 위쪽 공간에 맞춘다.
    frame(zoom, w, h, insets, view) {
      const room = Math.max(40, h - insets.top - insets.bottom),
        ratio = zoom / 6.95;
      const unit =
        Math.max(
          ((frame.top - frame.hands) * 1.04) / room,
          (frame.half * 2.1) / w,
        ) * ratio;
      const spare = Math.max(0, room * unit - frame.top * 1.02) / 2;
      view.top = frame.top + spare + insets.top * unit;
      view.span = h * unit;
      width.value = Math.min(OUTLINE * unit, 0.0022);
    },
    setOutline(on) {
      for (const edge of outlines) edge.visible = on;
    },
    // 다음 프레임도 그려야 하면 true.
    update(dt, angle, reduced) {
      if (reduced !== still) {
        still = reduced;
        springs.reset();
      }
      let turned = angle - lastTurn;
      lastTurn = angle;
      turned = ((((turned + 180) % 360) + 360) % 360) - 180;
      root.rotation.y = T.MathUtils.degToRad(angle);
      turnLight(root.rotation.y);
      if (still) {
        face(dt, 0);
        breathe();
        return false;
      }
      clock += dt;
      face(dt, blinking());
      breathe();
      if (dt > 0) springs.step(dt, T.MathUtils.degToRad(turned), clock, true);
      return true;
    },
    // 다른 스타일을 보는 동안 GPU 메모리만 비운다. 다시 그리면 자동으로 올라간다.
    release() {
      for (const { mesh } of paints) {
        mesh.geometry.dispose();
        mesh.material.uniforms.uMap.value?.dispose();
      }
      for (const skeleton of skeletons) skeleton.dispose();
    },
    dispose() {
      this.release();
      for (const { mesh, edge } of paints) {
        mesh.material.dispose();
        edge?.material.dispose();
      }
    },
    // 테스트와 벤치마크에서 읽는 값
    inspect: () => ({
      bones,
      morph: (name) => morphs.get(name)?.[0][0][morphs.get(name)[0][1]],
      springs: springs.count,
      frame,
    }),
  };
}

// 블렌더는 변형이 없는 메시에도 모든 셰이프 키를 내보낸다. 빈 것은 버린다.
function pruneMorphs(mesh) {
  const { geometry } = mesh,
    targets = geometry.morphAttributes.position;
  if (!targets) return;
  const names = Object.entries(mesh.morphTargetDictionary).sort(
    (x, y) => x[1] - y[1],
  );
  const kept = targets
    .map((_, i) => i)
    .filter((i) => {
      const { array } = targets[i];
      for (let j = 0; j < array.length; j++)
        if (Math.abs(array[j]) > 2e-5) return true;
      return false;
    });
  if (!kept.length) {
    geometry.morphAttributes = {};
    mesh.morphTargetDictionary = mesh.morphTargetInfluences = undefined;
    return;
  }
  for (const key of Object.keys(geometry.morphAttributes))
    geometry.morphAttributes[key] = kept.map(
      (i) => geometry.morphAttributes[key][i],
    );
  mesh.morphTargetDictionary = Object.fromEntries(
    kept.map((i, at) => [names[i][0], at]),
  );
  mesh.morphTargetInfluences = kept.map(() => 0);
}
