import { PersonStanding, VenetianMask, Wind, Shirt, Smile } from "lucide-react";
import characters from "virtual:characters";
export const languages = Object.fromEntries(
  Object.entries(
    import.meta.glob("./locales/*.json", { eager: true, import: "default" }),
  ).map(([path, data]) => {
    const code = path.split("/").pop().split(".")[0];
    return [code, { ...data, code }];
  }),
);
const colors = [
  "#362039",
  "#1c192c",
  "#80404c",
  "#d58a94",
  "#f7d595",
  "#e8dfef",
  "#745599",
  "#3d699a",
  "#fb86ba",
  "#fff0c2",
  "#60465f",
];
export const fields = {
  age: [20, 60, 24],
  height: [150, 190, 166],
  build: [0, 100, 45],
  bust: [78, 102, 88],
  waist: [54, 82, 64],
  hips: [80, 108, 92],
  arm: [48, 70, 56],
  skin: [
    "#fff0e5",
    "#ffdfce",
    "#ffc9b5",
    "#e8a17c",
    "#b97252",
    "#824932",
    "#593732",
  ],
  face: [0, 100, 50],
  eyes: [
    "#e43569",
    "#9f62e4",
    "#427adb",
    "#20a3a5",
    "#7aa851",
    "#bf721c",
    "#55362c",
    "#8cc0ff",
    "#b8274a",
  ],
  hair: colors,
  tip: [
    "#ffc2e9",
    "#fb86ba",
    "#f4a07f",
    "#ffe08f",
    "#a9dcb4",
    "#8ccbf2",
    "#b39cf0",
    "#fff6ee",
    "#5b3a4a",
  ],
  lids: ["round", "droopy", "upturned"],
  glint: ["clear", "sparkle", "dew"],
  length: [0, 100, 66],
  dress: [
    "#9b194e",
    "#251836",
    "#852b30",
    "#6941a3",
    "#295589",
    "#14696e",
    "#fff3e0",
    "#f05691",
    "#cc253c",
    "#c4bffc",
  ],
  mood: ["normal", "wink", "smile"],
  pose: ["joined", "heart", "open"],
};
// 색이 아니라 이름으로 고르는 항목은 선택지의 순서를 저장한다.
export const named = (key) => /^[a-z]/.test(fields[key][0]);
// 탭마다 프린세스를 비추는 구도
export const shots = ["full", "bust", "bust", "full", "bust"];
export const tabs = [
  ["body", PersonStanding, "age height build bust waist hips arm skin"],
  ["faceTab", VenetianMask, "face lids eyes glint skin"],
  ["hairTab", Wind, "hair tip length"],
  ["style", Shirt, "dress"],
  ["moodTab", Smile, "mood pose"],
];

// Persisted IDs are stable even if the gallery is reordered.
// 모델 파일이 있는 스타일의 수치는 그 파일의 값이 우선한다.
const sketches = [
  {
    id: 0,
    name: "gothic",
    values: {
      hair: "#362039",
      dress: "#9b194e",
      eyes: "#e43569",
      skin: "#ffdfce",
    },
  },
  {
    id: 1,
    name: "elf",
    values: {
      age: 31,
      height: 178,
      build: 28,
      bust: 83,
      waist: 60,
      hips: 87,
      arm: 65,
      face: 16,
      hair: "#e8dfef",
      dress: "#14696e",
      eyes: "#20a3a5",
      skin: "#fff0e5",
      length: 92,
    },
  },
  {
    id: 2,
    name: "sailor",
    values: {
      age: 25,
      height: 163,
      build: 67,
      bust: 85,
      waist: 71,
      hips: 94,
      arm: 54,
      face: 66,
      hair: "#3d699a",
      dress: "#295589",
      eyes: "#427adb",
      skin: "#e8a17c",
      length: 18,
    },
  },
  {
    id: 3,
    name: "idol",
    values: {
      age: 23,
      height: 159,
      build: 40,
      bust: 82,
      waist: 62,
      hips: 88,
      arm: 53,
      face: 82,
      hair: "#fb86ba",
      dress: "#f05691",
      eyes: "#9f62e4",
      skin: "#ffdfce",
      length: 59,
      mood: 1,
    },
  },
  {
    id: 4,
    name: "princess",
    values: {
      age: 18,
      height: 172,
      build: 62,
      bust: 95,
      waist: 69,
      hips: 101,
      arm: 59,
      face: 55,
      hair: "#fff0c2",
      dress: "#c4bffc",
      eyes: "#8cc0ff",
      skin: "#fff0e5",
      length: 80,
      tip: "#ffc2e9",
    },
  },
  {
    id: 5,
    name: "shrine",
    values: {
      age: 29,
      height: 169,
      build: 53,
      bust: 89,
      waist: 66,
      hips: 93,
      arm: 60,
      face: 32,
      hair: "#1c192c",
      dress: "#cc253c",
      eyes: "#bf721c",
      skin: "#fff0e5",
      length: 96,
    },
  },
];
const sliders = Object.fromEntries(
  Object.entries(fields)
    .filter(([, values]) => typeof values[0] === "number")
    .map(([key, values]) => [key, values[2]]),
);
export const styles = sketches.map((sketch) => {
  const before = { ...sliders, mood: 0, ...sketch.values },
    model = characters[sketch.name];
  if (!model) {
    const { tip: _, ...values } = before;
    return { ...sketch, values };
  }
  const order = (key) => Math.max(0, fields[key].indexOf(model[key]));
  return {
    ...sketch,
    ...model,
    authored: true,
    poses: model.poses && Object.entries(model.poses),
    // 머리끝 색과 눈매, 눈빛, 자세는 모델 파일이 있는 스타일에서만 고를 수 있다.
    values: {
      ...before,
      tip: fields.tip[0],
      mood: 0,
      ...model.values,
      lids: order("lids"),
      glint: order("glint"),
      pose: 0,
    },
    // 코드로 만든 캐릭터를 쓰던 때의 기본값
    before: sketch.name === "princess" ? null : before,
  };
});
export const find = (styleId) =>
  styles.find((item) => item.id === styleId) ?? styles[0];
// 스타일에 맞는 슬라이더의 최솟값과 최댓값, 또는 선택지
export function range(styleId, key) {
  const { age, poses, values } = find(styleId),
    options = fields[key];
  if (key === "age" && age) return age;
  if (key === "pose" && poses) return poses.map(([name]) => name);
  const own = values[key];
  // 모델의 기본색이 색상표에 없으면 끝에 더한다.
  return typeof own === "string" && !options.includes(own)
    ? [...options, own]
    : options;
}
// 선택지에 붙이는 이름. 자세는 스타일마다 이름이 다르다.
export function label(t, styleId, key, choice) {
  const poses = key === "pose" && find(styleId).poses,
    names = poses && poses.find(([name]) => name === choice)?.[1];
  return names ? (names[t.code] ?? names.en) : t[choice];
}
// { 나이: 값 } 표에서 사이 나이의 값을 직선으로 잇는다.
export function atAge(table, age) {
  const ages = Object.keys(table)
    .map(Number)
    .sort((a, b) => a - b);
  const next = ages.find((stop) => stop >= age) ?? ages.at(-1),
    last = ages.findLast((stop) => stop <= age) ?? next;
  if (next <= last) return table[next];
  return (
    table[last] + ((table[next] - table[last]) * (age - last)) / (next - last)
  );
}
// 18세 미만에서는 가슴과 엉덩이를 조절하지 않는다. 저장한 값은 그대로 둔다.
export const isMinor = (settings) => settings.age < 18;
export const offered = (settings, key) =>
  key in settings && !(isMinor(settings) && (key === "bust" || key === "hips"));
// 키를 직접 정하지 않았다면 나이에 맞는 추천 키를 따라간다.
export function change(settings, key, value) {
  const next = { ...settings, [key]: value },
    { heights } = find(settings.styleId);
  if (!heights) return next;
  if (key === "height") next.ownHeight = true;
  if (key === "age" && !settings.ownHeight)
    next.height = Math.round(atAge(heights, value));
  return next;
}
const pick = (choices) => choices[Math.floor(Math.random() * choices.length)];
export function preset(styleId = 0) {
  const style = find(styleId);
  return {
    styleId: style.id,
    ...style.values,
    ...(style.heights && { ownHeight: false }),
  };
}
// 모델을 쓸 수 없는 스타일이면 슬라이더가 숨는 나이를 뽑지 않는다.
export function randomize(ageable = () => true) {
  const result = preset(pick(styles).id);
  if ("ownHeight" in result) result.ownHeight = true;
  for (const key of Object.keys(fields)) {
    if (!(key in result)) continue;
    const options = range(result.styleId, key);
    if (named(key)) result[key] = Math.floor(Math.random() * options.length);
    else if (typeof options[0] === "number") {
      let [min, max] = options;
      if (key === "age" && !ageable(result.styleId)) min = Math.max(min, 18);
      result[key] = min + Math.floor(Math.random() * (max - min + 1));
    } else result[key] = pick(options);
  }
  return result;
}
// 색상표에서 바뀐 색. 예전 저장본의 색을 가장 가까운 새 색으로 옮긴다.
const renamed = { "#cccafc": "#c4bffc" };
// 저장본이 없으면 프린세스로 시작한다.
export function restore(snapshot) {
  if (!snapshot) return preset(4);
  try {
    const saved = JSON.parse(snapshot);
    const result = preset(saved?.styleId),
      style = find(result.styleId),
      // 새 모델이 들어오기 전의 저장본. 손대지 않은 항목은 새 기본값을 따른다.
      untouched =
        style.before && saved && !("tip" in saved)
          ? (key) => saved[key] === style.before[key]
          : () => false;
    for (const key of Object.keys(fields)) {
      if (!(key in result) || untouched(key)) continue;
      const options = range(style.id, key),
        value = renamed[saved?.[key]] ?? saved?.[key];
      const allowed = named(key)
        ? Number.isInteger(value) && value >= 0 && value < options.length
        : typeof options[0] === "number"
          ? Number.isInteger(value) &&
            value >= options[0] &&
            value <= options[1]
          : options.includes(value);
      if (allowed) result[key] = value;
      // 20~60세였던 예전 저장값은 새 범위의 가장 많은 나이로 옮긴다.
      else if (
        key === "age" &&
        Number.isInteger(value) &&
        value > options[1] &&
        value <= fields.age[1]
      )
        result.age = options[1];
    }
    if (untouched("height"))
      result.height = Math.round(atAge(style.heights, result.age));
    // 예전 저장값에는 표시가 없으므로 기본 키와 다르면 직접 정한 것으로 본다.
    if ("ownHeight" in result)
      result.ownHeight =
        typeof saved?.ownHeight === "boolean"
          ? saved.ownHeight
          : !untouched("height") && result.height !== style.values.height;
    return result;
  } catch {
    return preset();
  }
}
