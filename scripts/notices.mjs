// 빌드 결과에 들어가는 외부 패키지의 저작권과 라이선스 전문을 모은다.
//   npm run notices   public/THIRD_PARTY_NOTICES.txt를 새로 쓴다.
import { build } from "vite";
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

// 번들에 직접 섞여 드는 도구의 보조 코드
const helpers = { "\0vite/": "vite", "\0rolldown/": "rolldown" };
// 다른 패키지 안에 들어 있고 저작권자가 따로 있는 파일
const nested = {
  "three/examples/jsm/libs/meshopt_decoder.module.js": {
    name: "meshoptimizer",
    note: "Included in three as examples/jsm/libs/meshopt_decoder.module.js",
  },
};

export async function bundled() {
  const result = await build({
    logLevel: "error",
    build: { write: false },
  });
  const packages = new Set(),
    extras = new Set();
  for (const { output } of [result].flat())
    for (const { modules } of output)
      for (const id of Object.keys(modules ?? {})) {
        for (const [prefix, name] of Object.entries(helpers))
          if (id.startsWith(prefix)) packages.add(name);
        const path = id.split("node_modules/").at(-1).split("?")[0];
        if (!id.includes("node_modules/")) continue;
        packages.add(path.match(/^(@[^/]+\/)?[^/]+/)[0]);
        if (path in nested) extras.add(path);
      }
  return { packages: [...packages].sort(), extras: [...extras] };
}

function licence(name) {
  const folder = `node_modules/${name}/`,
    file = readdirSync(folder).find((entry) => /^licen[cs]e/i.test(entry));
  if (!file) throw new Error(name + "의 라이선스 파일이 없습니다.");
  // 도구 자신의 라이선스만 쓴다. 도구가 품은 패키지는 게임에 들어가지 않는다.
  return readFileSync(folder + file, "utf8")
    .split(/^#+ Licenses of bundled dependencies/m)[0]
    .trim();
}

async function write() {
  const { packages, extras } = await bundled(),
    line = "=".repeat(72);
  const parts = packages.map((name) => {
    const { license, homepage } = JSON.parse(
      readFileSync(`node_modules/${name}/package.json`, "utf8"),
    );
    return [name, license, homepage, "", licence(name)];
  });
  for (const path of extras) {
    const { name, note } = nested[path],
      owner = readFileSync("node_modules/" + path, "utf8").match(
        /^\/\/ (Copyright .+)$/m,
      )[1],
      terms = licence("three").split("\n\n");
    // MIT 전문은 같으므로 저작권 표시만 바꾼다.
    const body = terms.slice(
      terms.findIndex((text) => text.startsWith("Permission")),
    );
    parts.push([
      name,
      "MIT",
      note,
      "",
      ["The MIT License", owner, ...body].join("\n\n"),
    ]);
  }
  writeFileSync(
    "public/THIRD_PARTY_NOTICES.txt",
    "Luna Atelier includes the third-party software listed below.\n\n" +
      parts
        .map((part) => [line, ...part].filter((x) => x != null).join("\n"))
        .join("\n\n") +
      "\n",
  );
}

if (process.argv[1] === fileURLToPath(import.meta.url)) await write();
