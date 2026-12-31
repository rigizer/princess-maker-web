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
  ],
  hair: colors,
  length: [0, 100, 66],
  dress: [
    "#9b194e",
    "#251836",
    "#852b30",
    "#6941a3",
    "#295589",
    "#14696e",
    "#fff3e0",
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
export function generate(random = false) {
  return Object.fromEntries(
    Object.entries(fields).map(([key, a]) => [
      key,
      key === "mood"
        ? random
          ? Math.floor(Math.random() * 3)
          : 0
        : typeof a[0] === "number"
          ? random
            ? a[0] + Math.round(Math.random() * (a[1] - a[0]))
            : a[2]
          : a[
              random
                ? Math.floor(Math.random() * a.length)
                : key === "skin"
                  ? 1
                  : 0
            ],
    ]),
  );
}
