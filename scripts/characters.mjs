// public/models에 있는 캐릭터 설정 가운데 첫 화면부터 필요한 값만 모아 번들에 넣는다.
// 파일을 넣은 스타일만 새 모델로 바뀌고, 나머지는 코드로 만든 캐릭터를 쓴다.
//   node scripts/characters.mjs 파일.json   빠지거나 어긋난 항목을 알려 준다.
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { basename, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const numbers = [
  "age",
  "height",
  "build",
  "bust",
  "waist",
  "hips",
  "arm",
  "face",
  "length",
];

export function summary(config) {
  const { figure, defaults = {}, app = {} } = config;
  return {
    age: figure?.ages,
    heights:
      figure &&
      Object.fromEntries(
        Object.entries(figure.table).map(([age, row]) => [
          age,
          row.defaultHeight,
        ]),
      ),
    values: {
      ...Object.fromEntries(
        numbers.filter((key) => key in defaults).map((k) => [k, defaults[k]]),
      ),
      ...app.colours,
    },
    lids: app.lids,
    glint: app.glint,
    poses: app.poses,
  };
}

export function readCharacters(folder) {
  const found = {};
  if (!existsSync(folder)) return found;
  for (const file of readdirSync(folder).sort()) {
    if (!file.endsWith(".json")) continue;
    const name = basename(file, ".json");
    found[name] = summary(JSON.parse(readFileSync(join(folder, file), "utf8")));
    if (existsSync(join(folder, name + ".webp")))
      found[name].portrait = `models/${name}.webp`;
  }
  return found;
}

const id = "virtual:characters";
export function characters() {
  let folder;
  return {
    name: "characters",
    configResolved(config) {
      folder = join(config.publicDir || resolve("public"), "models");
    },
    resolveId: (source) => (source === id ? "\0" + id : null),
    load(source) {
      if (source !== "\0" + id) return null;
      for (const file of existsSync(folder) ? readdirSync(folder) : [])
        if (file.endsWith(".json")) this.addWatchFile(join(folder, file));
      return "export default " + JSON.stringify(readCharacters(folder));
    },
  };
}

// 프린세스의 시작 색과 자세 이름은 코드에 있으므로 app이 없어도 된다.
export function problems(config, name) {
  const list = [],
    need = (ok, text) => ok || list.push(text);
  const { figure, defaults, morphMap, poses, app } = config;
  need(figure?.ages?.[0] === 13 && figure.ages[1] === 30, "figure.ages");
  for (let age = 13; age <= 30; age++)
    need(figure?.table?.[age]?.defaultHeight, "figure.table." + age);
  for (const key of numbers)
    need(Number.isInteger(defaults?.[key]), "defaults." + key);
  need(
    figure?.table?.[defaults?.age]?.defaultHeight === defaults?.height,
    "defaults.height는 figure.table의 추천 키와 같아야 합니다",
  );
  for (const key of ["build", "bust", "waist", "hips", "face", "length"])
    need(typeof morphMap?.[key]?.rest === "number", "morphMap." + key);
  need(poses?.[config.recommendedPose], "recommendedPose");
  if (name === "princess" && !app) return list;
  for (const key of ["skin", "eyes", "hair", "tip", "dress"])
    need(/^#[0-9a-f]{6}$/.test(app?.colours?.[key]), "app.colours." + key);
  need(["round", "droopy", "upturned"].includes(app?.lids), "app.lids");
  need(["clear", "sparkle", "dew"].includes(app?.glint), "app.glint");
  const offered = Object.entries(app?.poses ?? {});
  need(offered.length > 0 && offered.length < 4, "app.poses는 1~3개");
  need(
    offered[0]?.[0] === config.recommendedPose,
    "app.poses의 첫 자세는 recommendedPose와 같아야 합니다",
  );
  for (const [pose, labels] of offered) {
    need(poses?.[pose], "poses." + pose);
    for (const lang of ["ko", "en", "ja"])
      need(labels[lang], `app.poses.${pose}.${lang}`);
  }
  return list;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? "").href)
  for (const file of process.argv.slice(2)) {
    const list = problems(
      JSON.parse(readFileSync(file, "utf8")),
      basename(file, ".json"),
    );
    console.log(
      file + (list.length ? "\n  " + list.join("\n  ") : " 이상 없음"),
    );
    if (list.length) process.exitCode = 1;
  }
