import * as T from "three";
import { figure } from "../../tools/characters/shared/body/recipe.mjs";
import { atAge, fields, isMinor } from "../customization";
import { createDrape } from "./drape";
import { createReach } from "./reach";
import {
  fitBudget,
  keepColours,
  setBackdrop,
  setPixelSize,
  soften,
  turnLight,
} from "./soft";
import { createSprings, findChains } from "./springs";
import { placeOf, turnOf } from "./world";

const tints = {
  skin: "skin",
  skin_face: "skin",
  iris: "eyes",
  hair: "hair",
  tip: "tip",
  gown_main: "dress",
};
// 표정별 모프. closes에 있는 모프는 눈까지 감으므로 깜빡임을 겹치지 않는다.
const expressions = {
  normal: {},
  wink: { blink_L: 1, smile: 0.7 },
  smile: { joy: 1 },
  closes: ["joy"],
};
// 눈매와 눈빛, 자세의 선택지마다 모델 파일에서 쓰는 이름
const lids = [null, "eye_droopy", "eye_upturned"],
  glints = [null, "hl_sparkle", "hl_dew"];
const sides = { left: 1, right: -1 };
// 나이별 등신. 모델 파일의 표가 없을 때 쓴다.
const heads = { 13: 5.1, 18: 5.6, 30: 6 },
  tall = { 13: 156, 14: 161, 15: 165, 16: 168, 17: 170, 18: 172 };
// 무대 배경의 밝은 색. 빛 반대쪽 윤곽에 옅게 비친다.
const STAGE = { colour: "#ff9cc4", power: 0.18 };
// 0도에서도 몸을 살짝 돌려 세운다.
const TURN = T.MathUtils.degToRad(-17);

// 사슬의 끝 뼈는 길이가 적혀 있지 않으므로 앞마디만큼 이어진다고 본다.
function tip(bone, into) {
  const next = bone.children.find((child) => child.isBone);
  if (next) return placeOf(next, into);
  const before = placeOf(bone.parent, new T.Vector3());
  placeOf(bone, into);
  return into.add(before.subVectors(into, before).clampLength(0, 0.13));
}

export function createRig({ scene, config }, style) {
  const rest = (key) =>
    config.morphMap?.[key]?.rest ?? config.defaults?.[key] ?? style.values[key];
  // 모델을 만든 모양에서 0, 슬라이더 양 끝에서 -1과 1이 된다.
  function signed(key, value) {
    const middle = rest(key),
      min = config.morphMap?.[key]?.min?.[0] ?? fields[key][0],
      max = config.morphMap?.[key]?.max?.[0] ?? fields[key][1],
      side = value < middle ? middle - min : max - middle;
    return side > 0 ? T.MathUtils.clamp((value - middle) / side, -1, 1) : 0;
  }
  const poses = config.app?.poses
    ? Object.keys(config.app.poses)
    : ["idle", "chest", "open"];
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

  const plain = (name) => name.replace(/\.\d+$/, ""),
    names = new Set(meshes.map((mesh) => plain(mesh.material.name))),
    links = Object.entries({ ...tints, ...config.tints }).filter(([name]) =>
      names.has(name === "tip" ? "hair" : name),
    );
  meshes.forEach(pruneMorphs);
  const look = soften(scene, fitBudget(names, config.materials));
  const { colour, power } = { ...STAGE, ...config.app?.backdrop };
  setBackdrop(colour, power);
  const morphs = new Map(),
    box = new T.Box3(),
    bounds = new T.Box3();
  for (const mesh of meshes) {
    // computeBoundingBox()는 모프 변화량까지 더하므로 기본 형상만 따로 잰다.
    bounds.union(
      box
        .setFromBufferAttribute(mesh.geometry.attributes.position)
        .applyMatrix4(mesh.material.uniforms.uBind.value),
    );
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
    const toParent = turnOf(node.parent, new T.Quaternion()).invert();
    nodes.set(name, {
      bone: node,
      toParent,
      bind: node.quaternion.clone(),
      posed: node.quaternion.clone(),
      world: node.matrixWorld.clone(),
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
  const arms = Object.entries(sides).map(([side, sign]) => ({
    upper: resolve(side + "UpperArm"),
    lower: resolve(side + "LowerArm"),
    hand: resolve(side + "Hand"),
    side,
    sign,
  }));
  function strike(name) {
    const ready = config.pose
        ? null
        : (config.poses?.[name] ?? config.poses?.[config.recommendedPose]),
      pose = config.pose ?? ready;
    for (const node of nodes.values()) node.posed.copy(node.bind);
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
    if (!pose)
      for (const { upper, lower, hand, sign } of arms) {
        a.setFromMatrixPosition(upper.world);
        b.setFromMatrixPosition(hand.world).sub(a);
        const angle = Math.atan2(-b.y, b.x * sign),
          drop = T.MathUtils.degToRad(66) - angle;
        if (drop > 0.1)
          rotate(
            upper,
            new T.Quaternion().setFromAxisAngle(a.set(0, 0, 1), -sign * drop),
          );
        rotate(
          lower,
          new T.Quaternion().setFromAxisAngle(a.set(1, 0, 0), -0.2),
        );
      }
    for (const node of nodes.values()) node.bone.quaternion.copy(node.posed);
    return !!pose;
  }

  const chains = findChains(
    bones,
    config.springs,
    config.outfit?.springs?.chains,
  );
  const springs = createSprings(chains, (name) => {
    const node = nodes.get(name);
    if (!node) return null;
    const head = placeOf(node.bone, new T.Vector3()),
      tail = tip(node.bone, new T.Vector3());
    const direction = tail.clone().sub(head),
      length = direction.length() || 0.05;
    return {
      bone: node.bone,
      rest: node.posed,
      toParent: turnOf(node.bone.parent, new T.Quaternion()).invert(),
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
    .map(([name, { bone, posed, toParent }]) => {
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
    if (/^(hair|skirt|cape)_/.test(name)) moving.add(bones.get(name));
  for (const chain of chains)
    for (const name of chain.bones) moving.add(bones.get(name));
  root.traverse((node) => {
    if (node !== root && !moving.has(node)) node.matrixAutoUpdate = false;
  });

  const frame = { top: 0, peak: 0, chin: 0, hands: 0, half: 0 };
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

  // 나이와 키, 팔 길이를 뼈 배율로 바꾸는 값. 모델을 만들 때와 같은 계산식을 쓴다.
  const ageable = morphs.has("age_young") && morphs.has("age_mature"),
    heights = style.heights ?? tall,
    joint = nodes.get(bone("head").name).world.elements[13],
    crown = config.figure?.crown ?? config.height ?? 1.72,
    // 계산식의 머리 높이는 머리 관절부터 잰다. 턱부터 잰 등신을 그에 맞춘다.
    headRatio = crown / (crown - joint) / 6.35;
  const recipe = {
    defaults: { arm: rest("arm") },
    figure: {
      ages: [13, 30],
      defaultAge: 18,
      crown,
      headJointY: joint,
      headHeight: crown - joint,
      figurePerCm: crown / 172,
      headHeightExponent: 0.3,
      armGain: 1,
      table: Object.fromEntries(
        Array.from({ length: 18 }, (_, i) => [
          i + 13,
          {
            heads: (ageable ? atAge(heads, i + 13) : 6.35) * headRatio,
            defaultHeight: ageable ? atAge(heights, i + 13) : 172,
          },
        ]),
      ),
      ...config.figure,
    },
  };
  const metre = 0.01 / recipe.figure.figurePerCm;
  function proportion(settings) {
    const { scales } = figure(recipe, settings);
    for (const [name, value] of Object.entries(scales))
      if (name !== "root") bone(name)?.scale.setScalar(value);
    return scales;
  }
  const refresh = () => {
    root.traverse((node) => {
      if (node !== root) node.updateMatrix();
    });
    root.updateMatrixWorld(true);
  };
  const reach = createReach({ meshes, nodes, resolve, arms }),
    drape = createDrape({
      meshes,
      nodes,
      resolve,
      chains,
      tip,
      ...config.drape,
    });
  let stance = null,
    planted = false;
  // 손이 놓일 자리는 모델을 만든 나이와 키에서 잰다.
  function take(name) {
    stance = name;
    const authored = strike(name),
      turn = root.rotation.y;
    planted = authored;
    root.rotation.y = 0;
    scene.scale.setScalar(1);
    proportion({});
    refresh();
    if (authored) reach.measure(config.reach?.[name]);
    root.rotation.y = turn;
  }

  // 슬라이더를 끄는 동안에는 설정이 프레임마다 바뀐다. 바뀐 설정에 딸린 것만 고친다.
  const painted = {},
    body = [
      "age",
      "height",
      "build",
      "bust",
      "waist",
      "hips",
      "arm",
      "length",
      "pose",
    ];
  let applied = {},
    shown = false,
    colours = keepColours();
  // 화면에 없는 동안 바꾼 색이 지금 보이는 캐릭터에 번지지 않게 한다.
  function apply(settings) {
    if (shown) return dress(settings);
    const visible = keepColours();
    colours();
    dress(settings);
    colours = keepColours();
    visible();
  }
  function dress(settings) {
    for (const [name, key] of links) {
      const colour = settings[key];
      if (!colour || colour === painted[name]) continue;
      look.paint(name, colour);
      painted[name] = colour;
    }
    const { age } = settings;
    setMorph("age_young", T.MathUtils.clamp((18 - age) / 5, 0, 1));
    setMorph("age_mature", T.MathUtils.clamp((age - 18) / 12, 0, 1));
    // 18세 미만에서는 가슴과 엉덩이 설정을 적용하지 않는다.
    if (isMinor(settings))
      settings = { ...settings, bust: rest("bust"), hips: rest("hips") };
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
    springs.trim(weights.hair_short);
    for (const [names, choice] of [
      [lids, settings.lids],
      [glints, settings.glint],
    ])
      names.forEach((name, i) => name && setMorph(name, +(i === choice)));
    const mood = moods[fields.mood[settings.mood]] ?? {};
    for (const name of faceMorphs) wanted[name] = mood[name] ?? 0;

    // 얼굴이나 색만 바뀌었다면 뼈와 손, 머리카락의 자리는 그대로다.
    if (body.some((key) => settings[key] !== applied[key])) settle(settings);
    applied = settings;
  }

  // 나이와 체형, 자세에 맞춰 뼈를 놓고 구도를 잡을 높이를 잰다.
  function settle(settings) {
    const name = poses[settings.pose] ?? poses[0];
    if (name !== stance) take(name);
    for (const { posed, bone } of nodes.values()) bone.quaternion.copy(posed);
    // 발을 바닥에 둔 채 전체를 키우고 머리와 몸통, 팔의 비율을 맞춘다.
    const scales = proportion(settings);
    scene.scale.setScalar(scales.root * metre);
    const spread = planted
      ? 0
      : T.MathUtils.degToRad(
          Math.max(0, signed("hips", settings.hips)) * 3 +
            Math.max(0, signed("build", settings.build)) * 2,
        );
    for (const { upper, sign } of arms) {
      a.set(0, 0, 1).applyQuaternion(upper.toParent);
      upper.bone.quaternion.premultiply(q.setFromAxisAngle(a, sign * spread));
    }
    const turn = root.rotation.y;
    root.rotation.y = 0;
    refresh();
    if (planted) reach.place(weights);
    drape.settle(weights);
    springs.measure();
    const size = (name) => a.setFromMatrixScale(bone(name).matrixWorld).x,
      headScale = size("head"),
      handScale = size("leftHand");
    frame.chin = placeOf(bone("head"), a).y;
    frame.top = frame.chin + (bounds.max.y - joint) * headScale;
    frame.hands = Infinity;
    frame.peak = frame.top;
    frame.half = 0;
    for (const { hand, lower } of arms) {
      placeOf(lower.bone, a);
      frame.half = Math.max(frame.half, Math.abs(a.x) + 0.06);
      placeOf(hand.bone, a);
      frame.hands = Math.min(frame.hands, a.y - 0.19 * handScale);
      // 머리 위로 든 손도 화면에 담는다.
      frame.peak = Math.max(frame.peak, a.y + 0.17 * handScale);
      frame.half = Math.max(frame.half, Math.abs(a.x) + 0.1);
    }
    root.rotation.y = turn;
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
    // 웃는 눈이 반쯤만 감기는 표정에서도 깜빡임을 더하지 않는다.
    const open = Math.max(0, 1 - shut * 2);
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
    authored: true,
    // 화면에 오르고 내릴 때 부른다.
    show() {
      shown = true;
      colours();
    },
    hide() {
      shown = false;
      colours = keepColours();
    },
    textures: () => look.textures(),
    ageable,
    apply,
    // 조작부 위쪽 공간에 near는 치마까지, bust는 얼굴과 가슴 위쪽을, full은 왕관부터
    // 구두까지를 담는다. 어느 구도에서든 끝까지 확대하면 얼굴이, 끝까지 축소하면
    // 전신이 보인다.
    frame(zoom, w, h, insets, view, shot) {
      const room = Math.max(40, h - insets.top - insets.bottom),
        wide = (frame.half * 2.1) / w,
        head = frame.top - frame.chin,
        full = Math.max((frame.peak * 1.04) / room, wide),
        start = {
          full,
          near: Math.max((frame.top * 0.6) / room, wide),
          bust: Math.max(head * 1.75, (head * 1.3 * room) / w) / room,
        }[shot],
        ratio = Math.log(zoom / 6.95);
      const unit =
        start *
        Math.exp(
          ratio < 0
            ? (ratio * Math.log((head * 1.15) / room / start)) /
                Math.log(3 / 6.95)
            : ratio * Math.max(1, Math.log(full / start) / Math.log(16 / 6.95)),
        );
      const top = T.MathUtils.lerp(
          frame.top,
          frame.peak,
          T.MathUtils.smoothstep(unit / full, 0.55, 1),
        ),
        spare = Math.max(0, room * unit - top * 1.02) / 2;
      view.top = top + spare + insets.top * unit;
      view.span = h * unit;
    },
    setPixelSize,
    setOutline(on) {
      for (const line of look.lines) line.visible = on;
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
      root.rotation.y = T.MathUtils.degToRad(angle) + TURN;
      turnLight(root.rotation.y - TURN);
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
      look.release();
      for (const skeleton of skeletons) skeleton.dispose();
    },
    dispose() {
      look.dispose();
      for (const texture of look.textures()) texture.source.data?.close?.();
      for (const skeleton of skeletons) skeleton.dispose();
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
