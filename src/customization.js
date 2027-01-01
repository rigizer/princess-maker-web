import { PersonStanding, VenetianMask, Wind, Shirt, Smile } from "lucide-react";
export const languages = Object.fromEntries(
  Object.entries(
    import.meta.glob("./locales/*.json", { eager: true, import: "default" }),
  ).map(([path, data]) => [path.split("/").pop().split(".")[0], data]),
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
    "#c63659",
    "#9f62e4",
    "#427adb",
    "#20a3a5",
    "#7aa851",
    "#bf721c",
    "#55362c",
  ],
  hair: colors,
  length: [0, 100, 66],
  dress: [
    "#9b194e",
    "#201725",
    "#251836",
    "#852b30",
    "#6941a3",
    "#295589",
    "#14696e",
    "#fff3e0",
    "#f05691",
    "#cc253c",
  ],
  mood: ["normal", "wink", "smile"],
};
export const tabs = [
  ["body", PersonStanding, "age height build bust waist hips arm skin"],
  ["faceTab", VenetianMask, "face eyes skin"],
  ["hairTab", Wind, "hair length"],
  ["style", Shirt, "dress"],
  ["moodTab", Smile, "mood"],
];

// Persisted IDs are stable even if the gallery is reordered.
export const styles = [
  {
    id: 0,
    name: "gothic",
    values: {
      hair: "#362039",
      dress: "#201725",
      eyes: "#c63659",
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
      age: 27,
      height: 172,
      build: 62,
      bust: 95,
      waist: 69,
      hips: 101,
      arm: 59,
      face: 55,
      hair: "#f7d595",
      dress: "#6941a3",
      eyes: "#427adb",
      skin: "#ffc9b5",
      length: 80,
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
const pick = (choices) => choices[Math.floor(Math.random() * choices.length)];
export function preset(styleId = 0) {
  const style = styles.find((item) => item.id === styleId) ?? styles[0];
  const defaults = Object.fromEntries(
    Object.entries(fields)
      .filter(([, values]) => typeof values[0] === "number")
      .map(([key, values]) => [key, values[2]]),
  );
  return { styleId: style.id, ...defaults, mood: 0, ...style.values };
}
export function randomize() {
  const result = preset(pick(styles).id);
  for (const [key, options] of Object.entries(fields)) {
    if (key === "mood")
      result[key] = Math.floor(Math.random() * options.length);
    else if (typeof options[0] === "number")
      result[key] =
        options[0] + Math.floor(Math.random() * (options[1] - options[0] + 1));
    else result[key] = pick(options);
  }
  return result;
}
export function restore(snapshot) {
  try {
    const saved = JSON.parse(snapshot);
    const result = preset(saved?.styleId);
    for (const [key, options] of Object.entries(fields)) {
      const value = saved?.[key];
      const allowed =
        key === "mood"
          ? Number.isInteger(value) && value >= 0 && value < options.length
          : typeof options[0] === "number"
            ? Number.isInteger(value) &&
              value >= options[0] &&
              value <= options[1]
            : options.includes(value);
      if (allowed) result[key] = value;
    }
    return result;
  } catch {
    return preset();
  }
}
