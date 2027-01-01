import { createServer } from "vite";
import { chromium } from "playwright";
import assert from "node:assert/strict";
import { existsSync, readFileSync, statSync } from "node:fs";
import { figure } from "./tools/characters/shared/body/recipe.mjs";
import { Quaternion, Vector3 } from "three";
import { problems } from "./scripts/characters.mjs";
import { routeStandIn } from "./scripts/stand-in.mjs";
import { bundled } from "./scripts/notices.mjs";
import { createQuality, estimateRefresh } from "./src/quality.js";
import { createTurntable } from "./src/turntable.js";
import { createSprings, findChains } from "./src/characters/springs.js";

const displays = [60, 90, 120, 144];
const names = ["gothic", "elf", "sailor", "idol", "princess", "shrine"],
  configs = names.map((name) =>
    JSON.parse(readFileSync(`public/models/${name}.json`, "utf8")),
  );
checkQuality();
checkTurntable();
checkSprings();
await checkNotices();
checkFiles();
const server = await createServer({
  server: { host: "127.0.0.1", port: 0, hmr: false, watch: null },
});
await server.listen();
let browser;
try {
  browser = await chromium.launch({
    executablePath: existsSync("/usr/bin/chromium")
      ? "/usr/bin/chromium"
      : undefined,
    args: ["--enable-unsafe-swiftshader"],
  });
  const page = await browser.newPage({ reducedMotion: "reduce" });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const url = server.resolvedUrls.local[0];
  await page.goto(url + "?debug=1&quality=0");
  await page.waitForSelector("canvas");
  const portrait = (id) => page.locator(`[data-style-id="${id}"]`);
  const selected = () =>
    page
      .locator('[data-style-id][aria-pressed="true"]')
      .getAttribute("data-style-id");
  assert.equal(await page.locator("[data-style-id]").count(), 6);
  // 저장본이 없으면 프린세스로 시작한다.
  assert.equal(await selected(), "4");
  await portrait(0).click();
  for (const [width, height] of [
    [390, 844],
    [820, 1180],
    [844, 390],
    [1366, 800],
  ]) {
    await page.setViewportSize({ width, height });
    const box = await page.locator("canvas").boundingBox();
    assert(box.height > 200 && box.width > 250);
    assert(
      await page
        .locator("canvas")
        .evaluate((c) => c.width > 0 && !!c.getContext("webgl2")),
    );
    for (let id = 0; id < 6; id++) {
      const bounds = await portrait(id).boundingBox();
      assert(
        bounds.width >= 30 &&
          bounds.x >= 0 &&
          bounds.y >= 0 &&
          bounds.x + bounds.width <= width &&
          bounds.y + bounds.height <= height,
      );
    }
    await page.screenshot({ path: "/tmp/" + width + ".png" });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  const language = page.locator("select");
  await language.selectOption("ja");
  await page.getByText("顔", { exact: true }).click();
  await language.selectOption("en");
  await page.getByText("Body", { exact: true }).click();
  const heights = configs.map(({ defaults }) => String(defaults.height));
  for (let id = 1; id < 6; id++) {
    await portrait(id).click();
    assert.equal(await selected(), String(id));
    assert.equal(await page.getByLabel("Height").inputValue(), heights[id]);
  }
  await page.getByTitle("Undo").click();
  assert.equal(await selected(), "4");
  await page.getByTitle("Redo").click();
  assert.equal(await selected(), "5");
  await page.getByLabel("Height").press("End");
  await page.getByTitle("Undo").click();
  assert.equal(await page.getByLabel("Height").inputValue(), heights[5]);
  await page.getByTitle("Redo").click();
  await page.getByText("Save", { exact: true }).click();
  await page.reload();
  assert.equal(await page.getByLabel("Height").inputValue(), "190");
  assert.equal(await selected(), "5");
  await page.getByText("Random", { exact: true }).click();
  const randomStyle = await selected();
  await page.getByText("Reset", { exact: true }).click();
  assert.equal(await selected(), randomStyle);
  assert.equal(
    await page.getByLabel("Height").inputValue(),
    heights[randomStyle],
  );
  for (let i = 0; i < 12; i++)
    await page.getByLabel("+30°", { exact: true }).click();
  assert.equal(await page.getByTitle("Auto rotate").innerText(), "0°");
  await checkLoop(page, portrait);
  await checkPrincess(browser, url, errors);
  await checkAge(browser, url, errors);
  await checkModel(browser, url, errors);
  await checkOptions(browser, url, errors);
  await checkJoinedHands(browser, url);
  await checkSteps(browser, url, server);
  await checkEach(browser, url, errors);
  await checkStyles(browser, url, errors);
  assert.deepEqual(errors, []);
  console.log("Browser checks passed");
} finally {
  await browser?.close();
  await server.close();
}

// 빌드에 새 패키지가 들어가면 npm run notices로 라이선스 고지도 갱신해야 한다.
async function checkNotices() {
  const text = readFileSync("public/THIRD_PARTY_NOTICES.txt", "utf8");
  for (const name of (await bundled()).packages)
    assert(text.includes(`\n${name}\n`), `라이선스 고지에 ${name}이 없습니다`);
}

function checkQuality() {
  const run = (quality, fps, seconds) => {
    quality.reset();
    for (let i = 0; i < fps * seconds; i++) quality.sample(1000 / fps);
  };
  for (const hz of displays) {
    const phone = createQuality(3);
    assert.equal(phone.current.ratio, 2);
    run(phone, hz, 20);
    assert.equal(phone.level, 0);
    run(phone, 62, 20); // 주사율보다 느려도 60fps를 지키면 화질을 유지한다.
    assert.equal(phone.level, 0, `${hz}Hz`);
    run(phone, 54, 0.7);
    assert.equal(phone.level, 1, "60fps에 못 미치면 바로 낮춘다");
    run(phone, hz, 2);
    assert.equal(phone.level, 1, "한 번 빨라졌다고 바로 올리지 않는다");
    run(phone, hz, 4);
    assert.equal(phone.level, 0);
    run(phone, 54, 0.7); // 올리자마자 다시 느려지면 더 오래 기다린다.
    run(phone, hz, 5);
    assert.equal(phone.level, 1);
    phone.sample(180); // 한 번 멈칫한 것은 무시한다.
    run(phone, 30, 0.7);
    assert.equal(phone.level, 3, "크게 느리면 두 단계를 내린다");
    const sorted = new Float32Array(100).fill(1000 / hz);
    sorted.fill(2000 / hz, 90);
    assert.equal(estimateRefresh(sorted), hz);
  }
  // 30fps로 제한된 기기에서는 화질을 낮춰도 이득이 없으므로 원래대로 돌린다.
  const capped = createQuality(2);
  run(capped, 30, 3.5);
  assert.equal(capped.level, 0);
  assert.equal(createQuality(1).current.ratio, 1);
}

function checkTurntable() {
  for (const hz of displays) {
    const turntable = createTurntable();
    turntable.spin(true);
    for (let i = 0; i < hz * 6.3; i++) turntable.advance(1 / hz);
    assert(
      Math.abs(turntable.angle - 180) < 0.5,
      `${hz}Hz ${turntable.angle}°`,
    );
  }
}

function checkSprings() {
  // 0.5초 동안 돌리고 놓은 뒤 0.1초마다 기울기를 적는다.
  const swing = (hz, velocity, group = "hair", short = 0) => {
    const bone = { quaternion: new Quaternion() };
    const springs = createSprings([{ group, bones: ["hair_0"] }], () => ({
      bone,
      rest: new Quaternion(),
      toParent: new Quaternion(),
      direction: new Vector3(0, -1, 0),
      length: 0.2,
      tail: new Vector3(0, 1.3, -0.15),
    }));
    springs.trim(short);
    const trace = [];
    let elapsed = 0,
      last = 0,
      moving = true;
    while (trace.length < 15) {
      springs.step(1 / hz, elapsed < 0.5 - 1e-6 ? velocity / hz : 0, 0, false);
      elapsed += 1 / hz;
      const mark = (trace.length + 1) * 0.1;
      const now = bone.quaternion.z;
      if (elapsed >= mark - 1e-6)
        trace.push(now + (last - now) * (elapsed - mark) * hz);
      last = now;
    }
    for (let i = 0; i < hz * 8; i++) moving = springs.step(1 / hz, 0, 0, false);
    assert.equal(moving, false, "머리카락은 결국 멎는다");
    return trace;
  };
  // 짧은 뒷머리는 어깨에 닿지 않도록 더 좁게 흔들린다.
  const widest = (short) =>
    Math.max(...swing(60, 6, "back", short).map(Math.abs));
  assert(widest(1) < widest(0) * 0.5);
  // 옷이 따로 정한 사슬에서는 소매를 더하고 마디별 한도를 따른다.
  const chains = findChains(
    new Map(),
    [
      { kind: "skirt", bones: ["skirt_0"] },
      { kind: "hair", bones: ["hair_0"] },
    ],
    [
      { bones: ["skirt_0"], maxAngleDeg: [6] },
      { bones: ["sleeve_left"], maxAngleDeg: [14] },
    ],
  );
  assert.deepEqual(
    chains.map(({ group, limits }) => [group, limits?.[0]]),
    [
      ["skirt", 6],
      ["hair", undefined],
      ["sleeve", 14],
    ],
  );
  for (const velocity of [0.5, 6]) {
    const ideal = swing(960, velocity),
      peak = Math.max(...ideal.map(Math.abs));
    assert(peak > 0.005);
    for (const hz of displays)
      swing(hz, velocity).forEach((value, i) =>
        assert(
          Math.abs(value - ideal[i]) < peak * 0.15,
          `${hz}Hz ${velocity}rad/s ${i}: ${value} ${ideal[i]}`,
        ),
      );
  }
}

async function checkLoop(page, portrait) {
  const state = () =>
    page.evaluate(() => {
      const { awake, calls, frames, programs, memory } = window.atelier.state;
      return { awake, calls, frames, programs, ...memory };
    });
  const asleep = () =>
    page.waitForFunction(() => !window.atelier.state.awake, null, {
      timeout: 5000,
    });
  const spin = page.getByTitle("Auto rotate");
  for (let id = 0; id < 6; id++) {
    await portrait(id).click();
    await asleep();
    const before = await state();
    assert(before.calls <= 14, `style ${id}: ${before.calls} draw calls`);
    await page.waitForTimeout(400);
    assert.equal((await state()).frames, before.frames, "멈추면 그리지 않는다");
    await page.getByLabel("Height").press("ArrowRight");
    await asleep();
    const after = await state();
    assert(after.frames > before.frames);
    assert.equal(after.geometries, before.geometries);
    assert.equal(after.textures, before.textures);
  }
  // 회전은 시간에 비례하고, 그동안 각도 글자 말고는 DOM이 바뀌지 않는다.
  await page.evaluate(() => {
    window.changes = [];
    new MutationObserver((records) => {
      for (const { target } of records)
        if (!target.parentElement?.closest(".angle"))
          window.changes.push(target.className || target.nodeName);
    }).observe(document.querySelector("main"), {
      subtree: true,
      childList: true,
      characterData: true,
      attributes: true,
    });
  });
  await spin.click();
  await page.waitForTimeout(300);
  const read = () =>
    page.evaluate(() => {
      window.changes.length = 0;
      return [
        performance.now(),
        parseInt(document.querySelector(".angle").textContent),
      ];
    });
  const [t0, a0] = await read();
  await page.waitForTimeout(2000);
  const changes = await page.evaluate(() => window.changes.slice());
  const [t1, a1] = await read();
  assert.deepEqual(changes, []);
  const speed = ((a1 - a0 + 360) % 360) / ((t1 - t0) / 1000);
  assert(speed > 24 && speed < 33, `rotation ${speed}°/s`);
  // 예약이 겹치면 한 화면 주기에 여러 번 그리게 된다.
  const extra = await page.evaluate(async () => {
    const before = window.atelier.state.frames;
    let ticks = 0;
    for (const end = performance.now() + 1500; performance.now() < end; ticks++)
      await new Promise(requestAnimationFrame);
    return window.atelier.state.frames - before - ticks;
  });
  assert(Math.abs(extra) <= 1, `frames beyond the display rate: ${extra}`);
  // 탭이 가려지면 쉬고, 돌아오면 이어서 돈다.
  const hide = (hidden) =>
    page.evaluate((value) => {
      Object.defineProperty(document, "hidden", {
        configurable: true,
        get: () => value,
      });
      document.dispatchEvent(new Event("visibilitychange"));
    }, hidden);
  await hide(true);
  assert.equal((await state()).awake, false);
  await hide(false);
  assert.equal((await state()).awake, true);
  await spin.click();
  await asleep();
  await page.getByLabel("-30°", { exact: true }).click();
}

async function checkPrincess(browser, url, errors) {
  const context = await browser.newContext();
  const page = await context.newPage();
  page.on("pageerror", (error) => errors.push(error.message));
  await routeStandIn(page);
  let release;
  const held = new Promise((resolve) => (release = resolve));
  await page.route("**/models/princess.json", async (route) => {
    await held;
    await route.fallback();
  });
  await page.addInitScript(() => (localStorage.lang = "en"));
  await page.goto(url + "?debug=1&quality=0");
  const portrait = (id) => page.locator(`[data-style-id="${id}"]`);
  await portrait(4).click();
  await page.getByText("Loading character").waitFor();
  // 불러오는 동안 다른 스타일을 골라도 그 스타일이 남아야 한다.
  await portrait(1).click();
  await page.waitForFunction(() => window.atelier.state.ready);
  await page.getByText("Loading character").waitFor({ state: "detached" });
  release();
  await page.waitForTimeout(500);
  assert(
    await page.evaluate(() =>
      window.atelier.state.rig.bones.has("hair_braid_1"),
    ),
  );
  await portrait(4).click();
  await page.waitForFunction(() => window.atelier.state.ready);

  const look = () =>
    page.evaluate(() => {
      const { rig, camera, calls, memory, programs } = window.atelier.state;
      const canvas = document.querySelector("canvas").getBoundingClientRect(),
        dock = document.querySelector(".dock").getBoundingClientRect();
      const place = (name) => rig.bones.get(name).matrixWorld.elements;
      const row = (y) =>
        canvas.top +
        ((camera.top - y) / (camera.top - camera.bottom)) * canvas.height;
      const column = (x) =>
        canvas.left +
        ((x - camera.left) / (camera.right - camera.left)) * canvas.width;
      const morphs = {};
      for (const name of [
        ...["build", "bust", "waist", "hips", "jaw"].flatMap((key) => [
          key + "_min",
          key + "_max",
        ]),
        ...["hair_short", "hair_long", "blink_L", "blink_R", "joy"],
      ])
        morphs[name] = rig.morph(name);
      const hand = place("leftHand"),
        other = place("rightHand"),
        elbow = place("leftLowerArm"),
        head = place("head");
      const scale = Math.hypot(head[0], head[1], head[2]);
      return {
        morphs,
        calls,
        programs,
        memory: memory.geometries + "/" + memory.textures,
        height: head[13] + (1.72 - 1.49) * scale,
        headScale: scale,
        handScale: Math.hypot(hand[0], hand[1], hand[2]),
        forearm: Math.hypot(
          hand[12] - elbow[12],
          hand[13] - elbow[13],
          hand[14] - elbow[14],
        ),
        hands: row(Math.min(hand[13], other[13]) - 0.17),
        sides: [column(other[12] - 0.06), column(hand[12] + 0.06)],
        face: [row(1.7 * (head[13] / 1.49)), row(head[13])],
        dock: dock.top,
        canvas: [canvas.top, canvas.left, canvas.right],
      };
    });
  // 시점이 옮겨 가는 0.5초를 기다린다.
  const settle = () => page.waitForTimeout(650);
  const slide = async (label, key) => {
    await page.getByLabel(label, { exact: true }).press(key);
    await settle();
  };
  for (const [width, height] of [
    [1366, 800],
    [820, 1180],
    [390, 844],
    [844, 390],
  ]) {
    await page.setViewportSize({ width, height });
    await page.getByText("Reset", { exact: true }).click();
    const clear = async (name) => {
      await settle();
      const view = await look(),
        where = `${name} ${width}x${height} ${JSON.stringify(view)}`;
      assert(view.hands < view.dock, "손이 조작부에 가린다: " + where);
      assert(view.face[1] < view.dock && view.face[0] > view.canvas[0], where);
      assert(
        view.sides[0] > view.canvas[1] && view.sides[1] < view.canvas[2],
        where,
      );
    };
    await clear("default");
    await slide("Height", "End");
    await slide("Arm length", "End");
    await clear("tallest");
  }

  await page.setViewportSize({ width: 1366, height: 800 });
  await page.getByText("Reset", { exact: true }).click();
  await settle();
  // 정점색의 세기를 색으로 읽으면 화면이 초록으로 물든다.
  const shot = (await page.locator("canvas").screenshot()).toString("base64");
  const green = await page.evaluate(async (data) => {
    const image = await createImageBitmap(
      await (await fetch("data:image/png;base64," + data)).blob(),
    );
    const canvas = new OffscreenCanvas(image.width, image.height),
      context = canvas.getContext("2d");
    context.drawImage(image, 0, 0);
    const { data: rgba } = context.getImageData(
      0,
      0,
      image.width,
      image.height,
    );
    let count = 0;
    for (let i = 0; i < rgba.length; i += 4)
      if (rgba[i + 1] > rgba[i] + 40 && rgba[i + 1] > rgba[i + 2] + 40) count++;
    return count;
  }, shot);
  assert(green < 20, `green pixels ${green}`);
  const first = await look();
  assert(first.calls <= 14, first.calls + " draw calls");
  for (const name of ["build_min", "waist_max", "jaw_min", "hair_long"])
    assert.equal(first.morphs[name], 0);
  for (const [key, meters] of [
    ["End", 1.9],
    ["Home", 1.5],
  ]) {
    await slide("Height", key);
    const view = await look();
    assert(Math.abs(view.height - meters) < 0.004, `${view.height} m`);
    assert(
      Math.abs(view.headScale / first.headScale - 1) < 0.05,
      "머리는 크게 변하지 않는다",
    );
    assert(
      Math.abs(view.handScale / first.handScale - 1) <
        Math.abs(meters / 1.72 - 1),
      "손은 키보다 적게 변한다",
    );
  }
  await page.getByText("Reset", { exact: true }).click();
  await slide("Arm length", "End");
  const long = await look();
  assert(Math.abs(long.forearm / first.forearm - 70 / 59) < 0.01);
  assert(Math.abs(long.handScale / first.handScale - 1) < 0.01);
  for (const [label, name] of [
    ["Build", "build"],
    ["Bust", "bust"],
    ["Waist", "waist"],
    ["Hips", "hips"],
  ]) {
    await slide(label, "End");
    assert.equal((await look()).morphs[name + "_max"], 1);
    await slide(label, "Home");
    const { morphs } = await look();
    assert.equal(morphs[name + "_min"], 1);
    assert.equal(morphs[name + "_max"], 0);
  }
  const edited = await look();
  assert.equal(
    edited.memory,
    first.memory,
    "슬라이더가 모델을 다시 만들지 않는다",
  );
  assert.equal(edited.programs, first.programs);

  // 감은 눈은 깜빡임이 지나가는 동안에도 뜨이지 않는다.
  await page.getByText("Mood", { exact: true }).click();
  await page.getByText("Wink", { exact: true }).click();
  await settle();
  const [least, most] = await page.evaluate(async () => {
    const { rig } = window.atelier.state;
    let least = 1,
      most = 0;
    for (const end = performance.now() + 7000; performance.now() < end;) {
      await new Promise(requestAnimationFrame);
      least = Math.min(least, rig.morph("blink_L"));
      most = Math.max(most, rig.morph("blink_R"));
    }
    return [least, most];
  });
  assert(least > 0.99, `wink ${least}`);
  assert(most > 0.5, `반대쪽 눈은 깜빡인다 ${most}`);

  // 웃는 눈에는 깜빡임을 겹치지 않는다.
  await page.getByText("Smile", { exact: true }).click();
  await settle();
  const smiling = await page.evaluate(async () => {
    const { rig } = window.atelier.state;
    let most = 0;
    for (const end = performance.now() + 7000; performance.now() < end;) {
      await new Promise(requestAnimationFrame);
      most = Math.max(most, rig.morph("blink_L"), rig.morph("blink_R"));
    }
    return [most, rig.morph("joy")];
  });
  assert.deepEqual(smiling, [0, 1]);
  await page.getByText("Wink", { exact: true }).click();

  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.waitForFunction(() => !window.atelier.state.awake);
  const calm = await look();
  assert.equal(calm.morphs.blink_R, 0);
  assert.equal(calm.morphs.blink_L, 1);
  // 스타일을 오가도 GPU 자원이 쌓이지 않는다.
  const counts = [];
  for (let i = 0; i < 3; i++) {
    await portrait(0).click();
    await settle();
    counts.push(
      await page.evaluate(() => JSON.stringify(window.atelier.state.memory)),
    );
    await portrait(4).click();
    await settle();
  }
  assert.equal(new Set(counts).size, 1, counts.join(" "));
  await page.goto(url + "?fps=1");
  await portrait(0).click();
  await page.locator(".dock button:has(.lucide-orbit)").click();
  await page.waitForFunction(() =>
    /fps[\s\S]*draws/.test(document.querySelector(".meter")?.textContent),
  );
  await context.close();
}

// 나이는 13~30세로 고른다.
async function checkAge(browser, url, errors) {
  const context = await browser.newContext({
    viewport: { width: 1366, height: 800 },
    reducedMotion: "reduce",
  });
  const page = await context.newPage();
  page.on("pageerror", (error) => errors.push(error.message));
  await routeStandIn(page);
  await page.addInitScript(() => (localStorage.lang = "en"));
  const visit = async (saved, style = 4) => {
    await page.goto(url + "?debug=1&quality=0");
    await page.evaluate(
      (value) => (localStorage.princess = JSON.stringify(value)),
      saved,
    );
    await page.reload();
    await page
      .locator(`[data-style-id="${style}"][aria-pressed="true"]`)
      .waitFor();
    await page.waitForFunction(() => window.atelier?.state.ready);
    await settle();
  };
  const settle = () => page.waitForTimeout(250);
  const slider = (label) => page.getByLabel(label, { exact: true });
  const value = async (label) => +(await slider(label).inputValue());
  const limits = async () => [
    await slider("Age").getAttribute("min"),
    await slider("Age").getAttribute("max"),
  ];
  const press = async (label, ...keys) => {
    for (const key of keys) await slider(label).press(key);
    await settle();
  };
  const look = () =>
    page.evaluate(() => {
      const { rig, camera, memory, programs } = window.atelier.state;
      const head = rig.bones.get("head").matrixWorld.elements,
        scale = Math.hypot(head[0], head[1], head[2]),
        canvas = document.querySelector("canvas").getBoundingClientRect(),
        dock = document.querySelector(".dock").getBoundingClientRect();
      const row = (y) =>
        canvas.top +
        ((camera.top - y) / (camera.top - camera.bottom)) * canvas.height;
      const stature = head[13] + (1.72 - 1.49) * scale;
      return {
        morphs: Object.fromEntries(
          ["age_young", "age_mature", "bust_min", "hips_max"].map((name) => [
            name,
            rig.morph(name),
          ]),
        ),
        stature,
        heads: (6.35 / 1.72) * (stature / scale),
        top: row(rig.frame.top) - canvas.top,
        hands: dock.top - row(rig.frame.hands),
        resources: [memory.geometries, memory.textures, programs].join(),
      };
    });

  // 스타일 번호가 없던 예전 저장본은 고딕 로맨틱으로 연다.
  await visit({ age: 24, height: 166 }, 0);

  await visit({ styleId: 4 });
  assert.deepEqual(await limits(), ["13", "30"]);
  assert.equal(await value("Age"), 18);
  const first = await look();
  for (const [key, age, height, heads, young, mature] of [
    ["Home", 13, 156, 5.1, 1, 0],
    ["End", 30, 172, 6, 0, 1],
  ]) {
    await press("Age", key);
    assert.equal(await value("Age"), age);
    assert.equal(await value("Height"), height, "추천 키를 따라간다");
    const view = await look();
    assert(Math.abs(view.stature - height / 100) < 0.004, `${view.stature} m`);
    assert(Math.abs(view.heads - heads) < 0.05, `${view.heads}등신`);
    assert.equal(view.morphs.age_young, young);
    assert.equal(view.morphs.age_mature, mature);
    assert.equal(view.resources, first.resources, "모델을 다시 만들지 않는다");
  }
  for (const [width, height] of [
    [390, 844],
    [844, 390],
    [1366, 800],
  ]) {
    await page.setViewportSize({ width, height });
    for (const key of ["Home", "End"]) {
      await press("Age", key);
      const view = await look();
      assert(
        view.top > 0 && view.hands > 0,
        `${key} ${width}x${height} ${JSON.stringify(view)}`,
      );
    }
  }

  // 18세 미만에서는 가슴과 엉덩이가 숨고 중립이 되며, 18세부터 값이 돌아온다.
  await page.getByText("Reset", { exact: true }).click();
  await press("Bust", "Home");
  await press("Hips", "End");
  await press("Height", "ArrowRight");
  const shaped = (await look()).morphs;
  assert.equal(shaped.bust_min, 1);
  assert.equal(shaped.hips_max, 1);
  await press("Age", "ArrowLeft");
  assert.equal(await value("Age"), 17);
  for (const label of ["Bust", "Hips"])
    assert.equal(await slider(label).count(), 0);
  // 나머지 체형 조절은 18세 미만에서도 모두 작동한다.
  const read = (name) =>
    page.evaluate((key) => window.atelier.state.rig.morph(key), name);
  const before = [await value("Build"), await value("Waist")];
  for (const [label, name] of [
    ["Build", "build"],
    ["Waist", "waist"],
  ])
    for (const [key, end] of [
      ["Home", "_min"],
      ["End", "_max"],
    ]) {
      await press(label, key);
      assert.equal(await read(name + end), 1, label);
    }
  assert.equal(await slider("Arm length").count(), 1);
  for (let i = 0; i < 4; i++) await page.getByTitle("Undo").click();
  assert.deepEqual([await value("Build"), await value("Waist")], before);
  const neutral = (await look()).morphs;
  assert.equal(neutral.bust_min, 0);
  assert.equal(neutral.hips_max, 0);
  // 키를 직접 정한 뒤에는 나이를 바꿔도 그대로다. 저장했다 열어도 같다.
  await page.getByText("Save", { exact: true }).click();
  await page.reload();
  await page.waitForFunction(() => window.atelier?.state.ready);
  await settle();
  assert.equal(await value("Age"), 17);
  await press("Age", "Home", "End");
  assert.equal(await value("Height"), 173);
  assert.equal(await value("Bust"), 78);
  assert.equal(await value("Hips"), 108);
  assert.equal((await look()).morphs.hips_max, 1);

  // 나이와 표정이 겹칠 때 쓰는 보정 모프는 두 값의 곱이다.
  await visit({ styleId: 4, age: 14, mood: 1 });
  const [both, young, closed] = await page.evaluate(() =>
    ["age_young__blink_L", "age_young", "blink_L"].map((name) =>
      window.atelier.state.rig.morph(name),
    ),
  );
  assert(closed > 0.99 && Math.abs(both - young * closed) < 1e-6, both);
  assert(Math.abs(both - 0.8) < 0.01);

  await visit({ styleId: 4, age: 15, height: 165, ownHeight: false });
  await press("Age", "Home");
  assert.equal(await value("Height"), 156, "저장한 뒤에도 추천 키를 따라간다");

  // 예전 저장값과 잘못된 값
  for (const [age, height, wanted, later] of [
    [27, 172, 27, 156],
    [45, 181, 30, 181],
    [12, 172, 18, 156],
    ["17", 172, 18, 156],
  ]) {
    await visit({ styleId: 4, age, height });
    assert.equal(await value("Age"), wanted);
    assert.equal(await value("Height"), height);
    await press("Age", "Home");
    assert.equal(await value("Height"), later);
  }

  await context.close();
}

// 머리끝 색, 눈매, 눈빛, 자세를 고르고 저장한다.
async function checkOptions(browser, url, errors) {
  const context = await browser.newContext({
    viewport: { width: 1366, height: 800 },
    reducedMotion: "reduce",
  });
  const page = await context.newPage();
  page.on("pageerror", (error) => errors.push(error.message));
  await page.addInitScript(() => (localStorage.lang = "en"));
  const ready = () => page.waitForFunction(() => window.atelier?.state.ready);
  const open = (tab) =>
    page.locator("nav").getByText(tab, { exact: true }).click();
  const picked = (key) =>
    page.locator(`[data-field="${key}"] .selected`).getAttribute("title");
  const stored = () =>
    page.evaluate(() => JSON.parse(localStorage.princess ?? "{}"));
  // 새 항목이 없던 예전 저장본과 잘못된 값은 기본값으로 연다.
  for (const extra of [{}, { tip: "#123456", lids: 7, glint: "1", pose: -1 }]) {
    await page.goto(url + "?debug=1&quality=0");
    await page.evaluate(
      (value) => (localStorage.princess = JSON.stringify(value)),
      { styleId: 4, age: 20, height: 170, dress: "#cccafc", ...extra },
    );
    await page.reload();
    await ready();
    await open("Face");
    assert.equal(await picked("lids"), "Round");
    assert.equal(await picked("glint"), "Clear");
    await open("Hair");
    assert.equal(await picked("tip"), "#ffc2e9");
    await open("Outfit");
    assert.equal(await picked("dress"), "#c4bffc", "바뀐 색으로 옮긴다");
    await open("Mood");
    assert.equal(await picked("pose"), "Hands joined");
    await open("Body");
    assert.equal(await page.getByLabel("Height").inputValue(), "170");
  }
  await open("Hair");
  await page.locator('[data-field="tip"] [title="#8ccbf2"]').click();
  await open("Face");
  await page.getByText("Droopy", { exact: true }).click();
  await page.getByText("Dew", { exact: true }).click();
  await open("Mood");
  await page.getByText("Open arms", { exact: true }).click();
  await page.getByTitle("Undo").click();
  assert.equal(await picked("pose"), "Hands joined");
  await page.getByTitle("Redo").click();
  assert.equal(await picked("pose"), "Open arms");
  await page.getByText("Save", { exact: true }).click();
  await page.reload();
  await ready();
  const { tip, lids, glint, pose } = await stored();
  assert.deepEqual([tip, lids, glint, pose], ["#8ccbf2", 1, 2, 2]);
  await open("Hair");
  assert.equal(await picked("tip"), "#8ccbf2");
  await page.getByText("Reset", { exact: true }).click();
  assert.equal(await picked("tip"), "#ffc2e9");
  await context.close();
}

// 저장소의 프린세스 모델이 용량과 드로우콜 기준을 지키고 모든 설정에 반응하는지 본다.
async function checkModel(browser, url, errors) {
  const folder = "public/models/";
  const config = JSON.parse(readFileSync(folder + "princess.json", "utf8"));
  const file = config.model ?? "princess.glb";
  assert(statSync(folder + file).size < 5_000_000);
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 },
    reducedMotion: "reduce",
  });
  const page = await context.newPage();
  const problems = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error" || /models|프린세스/.test(message.text()))
      problems.push(message.text());
  });
  await page.addInitScript(() => (localStorage.lang = "en"));
  await page.goto(url + "?debug=1&quality=0");
  await page.locator('[data-style-id="4"]').click();
  await page.waitForFunction(() => window.atelier.state.ready);
  const slider = (label) => page.getByLabel(label, { exact: true });
  const settle = () => page.waitForTimeout(300);
  const look = () =>
    page.evaluate(() => {
      const { rig, camera, calls } = window.atelier.state,
        { top, bottom, height } = document
          .querySelector("canvas")
          .getBoundingClientRect(),
        dock = document.querySelector(".dock").getBoundingClientRect();
      let triangles = 0;
      const seen = new Set();
      let root = rig.bones.get("head");
      while (root.parent) root = root.parent;
      root.traverse(({ geometry }) => {
        if (geometry && !seen.has(geometry)) {
          seen.add(geometry);
          triangles += geometry.index.count / 3;
        }
      });
      const row = (y) =>
        top + ((camera.top - y) / (camera.top - camera.bottom)) * height;
      return {
        calls,
        triangles,
        scales: ["head", "leftHand", "hips"].map((name) => {
          const m = rig.bones.get(name).matrixWorld.elements;
          return Math.hypot(m[0], m[1], m[2]);
        }),
        crown: row(rig.frame.top) - top,
        chin: dock.top - row(rig.frame.chin),
        face:
          (height * (rig.frame.top - rig.frame.chin)) /
          (camera.top - camera.bottom),
        glow: getComputedStyle(document.querySelector(".glow")).opacity,
        shoes: dock.top - row(0),
        inside: row(0) < bottom,
      };
    });
  const morph = (name) =>
    page.evaluate((key) => window.atelier.state.rig.morph(key), name);
  await settle();
  const near = await look();
  const open = (tab) =>
    page.locator("nav").getByText(tab, { exact: true }).click();
  await open("Body");
  for (const key of ["Home", "End"]) {
    await slider("Age").press(key);
    await settle();
    const view = await look();
    // 모델을 만들 때 쓰는 계산식과 게임의 비율이 같다.
    const age = key === "Home" ? 13 : 30,
      height = key === "Home" ? 156 : 172,
      { scales } = figure(config, { age, height }),
      metre = 0.01 / config.figure.figurePerCm,
      trunk = scales.root * scales.spine * metre;
    [
      trunk * scales.neck * scales.head,
      trunk * scales.leftShoulder * scales.leftUpperArm * scales.leftHand,
      scales.root * metre,
    ].forEach((wanted, i) =>
      assert(Math.abs(view.scales[i] / wanted - 1) < 0.002, `${i} ${wanted}`),
    );
    assert(view.calls <= 14 && view.triangles <= 50000, JSON.stringify(view));
    // 체형 탭에서는 왕관부터 구두까지 조작부에 가리지 않는다.
    assert(
      view.crown > 0 && view.shoes > 0 && view.inside,
      JSON.stringify(view),
    );
    assert.equal(await morph(key === "Home" ? "age_young" : "age_mature"), 1);
  }
  // 첫 화면은 전신보다 가깝고, 얼굴과 헤어 탭은 상반신을 크게 비춘다.
  await page.getByText("Reset", { exact: true }).click();
  await settle();
  const again = await look();
  assert(Math.abs(again.face - near.face) < 0.5, "초기화하면 첫 구도로 간다");
  await open("Body");
  await settle();
  const full = await look();
  assert(near.face > full.face * 1.4, `${near.face} ${full.face}`);
  assert.equal(full.glow, "1");
  for (const tab of ["Face", "Hair", "Mood"]) {
    await open("Outfit");
    await settle();
    assert(Math.abs((await look()).face - full.face) < 0.5);
    await open(tab);
    await settle();
    const bust = await look();
    assert(
      bust.face > near.face * 1.4 && bust.crown > 0 && bust.chin > 20,
      tab,
    );
  }
  // 탭의 구도에서도 직접 확대하고 축소할 수 있다.
  const bust = (await look()).face;
  await page.locator(".dock button:has(.lucide-plus)").click();
  await settle();
  assert((await look()).face > bust * 1.1);
  for (let i = 0; i < 9; i++)
    await page.locator(".dock button:has(.lucide-minus)").click();
  await settle();
  const far = await look();
  assert(far.shoes > 0 && far.crown > 0, "끝까지 축소하면 전신이 보인다");
  // 움직임을 줄이지 않는 기기에서는 시점이 이어서 옮겨 간다.
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await open("Body");
  await page.waitForTimeout(900);
  const spans = await page.evaluate(async () => {
    const { camera } = window.atelier.state,
      seen = new Set();
    [...document.querySelectorAll("nav button")][1].click();
    for (const end = performance.now() + 900; performance.now() < end;) {
      await new Promise(requestAnimationFrame);
      seen.add((camera.top - camera.bottom).toFixed(4));
    }
    return [...seen].map(Number);
  });
  assert(spans.length > 2, `${spans.length} steps`);
  assert(spans.every((span, i) => !i || span < spans[i - 1]));
  await page.emulateMedia({ reducedMotion: "reduce" });
  await open("Body");
  for (const [tab, label, low, high] of [
    ["Body", "Build", "build_min", "build_max"],
    ["Body", "Bust", "bust_min", "bust_max"],
    ["Body", "Waist", "waist_min", "waist_max"],
    ["Body", "Hips", "hips_min", "hips_max"],
    ["Face", "Face shape · jaw width", "jaw_min", "jaw_max"],
    ["Hair", "Hair length", "hair_short", "hair_long"],
  ]) {
    await page.locator("nav").getByText(tab, { exact: true }).click();
    await slider(label).press("Home");
    await settle();
    assert.equal(await morph(low), 1, label);
    await slider(label).press("End");
    await settle();
    assert.equal(await morph(high), 1, label);
  }
  // 눈매와 눈빛은 하나만 켜지고, 자세를 바꾸면 손이 옮겨 간다.
  await open("Face");
  for (const [choice, on, off] of [
    ["Droopy", "eye_droopy", "eye_upturned"],
    ["Upturned", "eye_upturned", "eye_droopy"],
    ["Sparkle", "hl_sparkle", "hl_dew"],
    ["Dew", "hl_dew", "hl_sparkle"],
  ]) {
    await page.getByText(choice, { exact: true }).click();
    await settle();
    assert.equal(await morph(on), 1, choice);
    assert.equal(await morph(off), 0, choice);
  }
  await page.getByText("Round", { exact: true }).click();
  await settle();
  assert.equal(await morph("eye_upturned"), 0);
  const hands = () =>
    page.evaluate(() =>
      ["leftHand", "rightHand"].map((name) =>
        window.atelier.state.rig.bones
          .get(name)
          .matrixWorld.elements.slice(12, 15),
      ),
    );
  const apart = ([a, b]) => Math.hypot(...a.map((v, i) => v - b[i]));
  await page.getByText("Reset", { exact: true }).click();
  await settle();
  const joined = await hands();
  assert(apart(joined) < 0.18, `${joined}`);
  await open("Mood");
  await page.getByText("Hand on heart", { exact: true }).click();
  await settle();
  const heart = await hands();
  assert(heart[1][1] > joined[1][1] + 0.15, `${heart}`);
  await page.getByText("Open arms", { exact: true }).click();
  await settle();
  const wide = await hands();
  assert(apart(wide) > 0.45, `${wide}`);
  await page.getByText("Hands joined", { exact: true }).click();
  await settle();
  (await hands()).flat().forEach((value, i) => {
    assert(Math.abs(value - joined.flat()[i]) < 1e-4, "처음 자세로 돌아온다");
  });
  // 팔 길이와 나이가 달라져도 모은 손은 벌어지지 않는다.
  await open("Body");
  for (const label of ["Arm length", "Age"])
    for (const key of ["Home", "End"]) {
      await slider(label).press(key);
      await settle();
      assert(apart(await hands()) < 0.18, `${label} ${key}`);
    }
  // 긴 뒷머리는 나이와 자세가 달라져도 등 뒤 가까이에 놓인다.
  for (const key of ["Home", "End"]) {
    await slider("Age").press(key);
    await settle();
    const gaps = await page.evaluate(() => {
      const { bones } = window.atelier.state.rig,
        at = (name) => bones.get(name).matrixWorld.elements,
        m = at("upperChest"),
        size = Math.hypot(m[8], m[10]);
      // 몸통의 앞뒤 방향으로 잰 거리
      return ["hair_back2_3", "hair_back3_3", "hair_back4_3"].map((name) => {
        const p = at(name);
        return ((m[12] - p[12]) * m[8] + (m[14] - p[14]) * m[10]) / size / size;
      });
    });
    assert(
      gaps.every((gap) => gap > 0.08 && gap < 0.19),
      `${key} ${gaps}`,
    );
  }
  await page.locator("nav").getByText("Mood", { exact: true }).click();
  await page.getByText("Smile", { exact: true }).click();
  await settle();
  assert.equal(await morph("joy"), 1);
  await page.getByText("Wink", { exact: true }).click();
  await settle();
  assert.equal(await morph("blink_L"), 1);
  assert.equal(await morph("blink_R"), 0);
  assert.deepEqual(problems, []);
  await context.close();
}

// 손을 앞에 모은 자세에서는 팔 길이를 바꿔도 손이 떨어지거나 지나치지 않는다.
async function checkJoinedHands(browser, url) {
  const page = await browser.newPage();
  await routeStandIn(page, {
    pose: {
      leftUpperArm: [0, 0, -70],
      rightUpperArm: [0, 0, 70],
      leftLowerArm: [0, 0, -130],
      rightLowerArm: [0, 0, 130],
    },
  });
  await page.addInitScript(() => (localStorage.lang = "en"));
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto(url + "?debug=1&quality=0");
  await page.locator('[data-style-id="4"]').click();
  await page.waitForFunction(() => window.atelier.state.ready);
  const places = () =>
    page.evaluate(() =>
      ["leftHand", "rightHand", "leftLowerArm"].map((name) =>
        Array.from(
          window.atelier.state.rig.bones
            .get(name)
            .matrixWorld.elements.slice(12, 15),
        ),
      ),
    );
  const gap = (a, b) => Math.hypot(...a.map((value, i) => value - b[i]));
  const before = await places();
  assert(Math.abs(before[0][0]) < 0.16);
  for (const key of ["End", "Home"]) {
    await page.getByLabel("Arm length").press(key);
    await page.waitForTimeout(400);
    const after = await places();
    assert(gap(after[0], before[0]) < 0.003, `${key} ${after}`);
    assert(gap(after[1], before[1]) < 0.003, `${key} ${after}`);
    assert(gap(after[2], before[2]) > 0.01, "팔꿈치가 길이 차이를 맡는다");
  }
  await page.close();
}

// 바뀐 설정만 고쳐도 처음부터 모두 적용한 것과 같은 모습이 된다.
async function checkSteps(browser, url, server) {
  const { preset } = await server.ssrLoadModule("/src/customization.js");
  const first = preset(4),
    steps = [
      { age: 13, height: 156 },
      { hair: "#1c192c", tip: "#8ccbf2", skin: "#b97252" },
      { arm: 70 },
      { face: 100, length: 0, mood: 1, lids: 1, glint: 2 },
      { pose: 1 },
      { age: 27, height: 183, waist: 82, bust: 102 },
      { dress: "#14696e", eyes: "#e43569" },
      { pose: 2, length: 100 },
    ];
  const last = Object.assign({}, first, ...steps);
  const shots = [];
  for (const plan of [
    [
      first,
      ...steps.map((_, i) => ({
        ...first,
        ...Object.assign({}, ...steps.slice(0, i + 1)),
      })),
    ],
    [last],
  ]) {
    const page = await browser.newPage({
      viewport: { width: 400, height: 700 },
      reducedMotion: "reduce",
    });
    await page.addInitScript(
      (settings) => (localStorage.princess = JSON.stringify(settings)),
      plan[0],
    );
    await page.goto(url + "?debug=1&quality=0");
    await page.waitForFunction(() => window.atelier?.state.ready);
    // 배경의 빛은 천천히 밝아지므로 캐릭터만 비교한다.
    await page.addStyleTag({ content: ".glow { display: none }" });
    for (const settings of plan) {
      await page.evaluate((next) => window.atelier.setSettings(next), settings);
      await page.waitForTimeout(150);
    }
    shots.push({
      bones: await page.evaluate(() =>
        [...window.atelier.state.rig.bones.values()].flatMap((bone) =>
          Array.from(bone.matrixWorld.elements),
        ),
      ),
      picture: await page.locator("canvas").screenshot(),
    });
    await page.close();
  }
  const [stepped, whole] = shots;
  assert(stepped.bones.length > 1000);
  stepped.bones.forEach((value, i) =>
    assert(Math.abs(value - whole.bones[i]) < 1e-5, `${i} ${value}`),
  );
  assert(stepped.picture.equals(whole.picture));
}

// 모델 폴더의 모든 캐릭터가 게임에 필요한 값과 용량 기준을 갖췄는지 본다.
function checkFiles() {
  const folder = "public/models/";
  names.forEach((name, i) => {
    assert.deepEqual(problems(configs[i], name), [], name);
    const size = statSync(folder + (configs[i].model ?? name + ".glb")).size;
    assert(size < 5_000_000, `${name} ${size}`);
    assert(statSync(folder + name + ".webp").size < 20_000, name);
  });
}

// 모든 스타일의 크기와 구도, 선택 항목, 어린 나이의 제한을 휴대폰 화면에서 본다.
async function checkEach(browser, url, errors) {
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 },
    reducedMotion: "reduce",
  });
  const page = await context.newPage();
  page.on("pageerror", (error) => errors.push(error.message));
  await page.addInitScript(() => (localStorage.lang = "en"));
  await page.goto(url + "?debug=1&quality=0");
  const asleep = () =>
    page.waitForFunction(
      () => window.atelier.state.ready && !window.atelier.state.awake,
    );
  const open = (tab) =>
    page.locator("nav").getByText(tab, { exact: true }).click();
  const option = (key) => page.locator(`[data-field="${key}"] button`);
  const morphs = (...keys) =>
    page.evaluate(
      (list) => list.map((key) => window.atelier.state.rig.morph(key)),
      keys,
    );
  const look = () =>
    page.evaluate(() => {
      const { rig, camera, calls } = window.atelier.state,
        { top, height } = document
          .querySelector("canvas")
          .getBoundingClientRect(),
        dock = document.querySelector(".dock").getBoundingClientRect();
      let root = rig.bones.get("head"),
        triangles = 0,
        side = 0;
      while (root.parent) root = root.parent;
      const seen = new Set();
      root.traverse(({ geometry, material }) => {
        if (!geometry || seen.has(geometry)) return;
        seen.add(geometry);
        triangles += geometry.index.count / 3;
        for (const { value } of Object.values(material.uniforms ?? {}))
          if (value?.isTexture)
            side = Math.max(side, value.image.width, value.image.height);
      });
      const row = (y) =>
        top + ((camera.top - y) / (camera.top - camera.bottom)) * height;
      return {
        calls,
        triangles,
        side,
        crown: row(rig.frame.peak) - top,
        shoes: dock.top - row(0),
      };
    });
  for (const [id, name] of names.entries()) {
    const config = configs[id],
      poses = config.app
        ? Object.values(config.app.poses).map(({ en }) => en)
        : ["Hands joined", "Hand on heart", "Open arms"];
    await page.locator(`[data-style-id="${id}"]`).click();
    await open("Body");
    const age = page.getByLabel("Age", { exact: true });
    assert.equal(await age.inputValue(), String(config.defaults.age));
    for (const [key, years] of [
      ["Home", 13],
      ["End", 30],
    ]) {
      await age.press(key);
      await asleep();
      assert.equal(
        +(await page.getByLabel("Height").inputValue()),
        config.figure.table[years].defaultHeight,
      );
      const young = years < 18;
      for (const field of ["Bust", "Hips"])
        assert.equal(await page.getByLabel(field).count(), young ? 0 : 1);
      if (young)
        assert.deepEqual(
          await morphs("bust_min", "bust_max", "hips_min", "hips_max"),
          [0, 0, 0, 0],
        );
      assert.deepEqual(
        await morphs("age_young", "age_mature"),
        young ? [1, 0] : [0, 1],
      );
      const view = await look();
      assert(
        view.calls <= 14 && view.triangles <= 50000 && view.side <= 2048,
        name + JSON.stringify(view),
      );
      assert(view.crown > 0 && view.shoes > 0, name + JSON.stringify(view));
    }
    await open("Face");
    for (const [field, on] of [
      ["lids", [null, "eye_droopy", "eye_upturned"]],
      ["glint", [null, "hl_sparkle", "hl_dew"]],
    ])
      for (let i = 0; i < 3; i++) {
        await option(field).nth(i).click();
        await asleep();
        assert.deepEqual(
          await morphs(...on.slice(1)),
          on.slice(1).map((_, k) => +(k === i - 1)),
          `${name} ${field} ${i}`,
        );
      }
    await open("Hair");
    assert((await option("tip").count()) >= 9);
    // 가장 짧은 뒷머리는 머리에 붙은 모양 그대로여야 접히거나 벌어지지 않는다.
    if (name === "gothic") {
      const back = () =>
        page.evaluate(() => {
          const { bones } = window.atelier.state.rig,
            head = bones.get("head").matrixWorld.clone().invert();
          return [...bones]
            .filter(([bone]) => /^hair_back/.test(bone))
            .flatMap(([, { matrixWorld }]) =>
              matrixWorld.clone().premultiply(head).elements.slice(12, 15),
            );
        });
      const length = page.getByLabel("Hair length"),
        set = [];
      for (const key of ["Home", "End"]) {
        await open("Body");
        await age.press(key);
        await open("Hair");
        await length.press("Home");
        await asleep();
        set.push(await back());
      }
      assert(set[0].length > 9);
      set[0].forEach((value, i) =>
        assert(Math.abs(value - set[1][i]) < 1e-3, name + " 짧은 머리"),
      );
    }
    await open("Mood");
    assert.deepEqual(await option("pose").allInnerTexts(), poses);
    const hands = new Set();
    for (let i = 0; i < poses.length; i++) {
      await option("pose").nth(i).click();
      await asleep();
      hands.add(
        await page.evaluate(() =>
          ["leftHand", "rightHand"]
            .flatMap((hand) => [
              ...window.atelier.state.rig.bones
                .get(hand)
                .matrixWorld.elements.slice(12, 15),
            ])
            .map((value) => value.toFixed(2))
            .join(),
        ),
      );
    }
    assert.equal(hands.size, poses.length, name + " 자세마다 손이 다르다");
  }
  await context.close();
}

// 여섯 스타일이 모두 모델 파일을 쓸 때의 전환, 메모리, 예전 저장본을 본다.
async function checkStyles(browser, url, errors) {
  const context = await browser.newContext({
    viewport: { width: 1366, height: 800 },
    reducedMotion: "reduce",
  });
  const page = await context.newPage();
  page.on("pageerror", (error) => errors.push(error.message));
  await page.addInitScript(() => {
    localStorage.lang = "en";
    // 미리 받기가 아래에서 세는 요청에 섞이지 않게 한다.
    Object.defineProperty(navigator, "connection", {
      get: () => ({ saveData: true }),
    });
  });
  const portrait = (id) => page.locator(`[data-style-id="${id}"]`);
  const ready = () => page.waitForFunction(() => window.atelier?.state.ready);
  const open = (tab) =>
    page.locator("nav").getByText(tab, { exact: true }).click();
  const stored = () => page.evaluate(() => JSON.parse(localStorage.princess));
  const save = () => page.locator("button.primary").click();
  const picked = (key) =>
    page.locator(`[data-field="${key}"] .selected`).getAttribute("title");
  const restore = async (value) => {
    await page.evaluate(
      (saved) => (localStorage.princess = JSON.stringify(saved)),
      value,
    );
    await page.reload();
    await ready();
  };
  // 읽는 동안에도 보던 캐릭터가 남고, 마지막에 고른 스타일이 나타난다.
  await page.goto(url + "?debug=1&quality=0");
  await ready();
  let release;
  const held = new Promise((resolve) => (release = resolve));
  await page.route("**/models/{gothic,elf}.json", async (route) => {
    await held;
    await route.fallback();
  });
  await portrait(0).click();
  await page.locator(".loading.next").waitFor();
  const during = await page.evaluate(() => {
    const { ready, calls, rig } = window.atelier.state;
    return { ready, calls, rig: !!rig };
  });
  assert(!during.ready && during.calls > 5 && during.rig);
  await portrait(1).click();
  release();
  await ready();
  await page.locator(".loading").waitFor({ state: "detached" });
  await open("Mood");
  assert.equal(await picked("pose"), configs[1].app.poses.idle.en);

  // 보이지 않는 캐릭터의 색이 지금 보이는 캐릭터에 번지지 않는다.
  await page.addStyleTag({ content: ".glow{display:none}" });
  const picture = async () => {
    await page.waitForFunction(() => !window.atelier.state.awake);
    return (await page.locator("canvas").screenshot()).toString("base64");
  };
  await portrait(4).click();
  await ready();
  const first = await picture();

  // 여섯 명을 여러 번 오가도 그래픽 메모리가 늘지 않는다.
  const memory = [];
  for (let round = 0; round < 3; round++) {
    for (const id of [0, 1, 2, 3, 5, 4]) {
      await portrait(id).click();
      await ready();
    }
    await page.waitForFunction(() => !window.atelier.state.awake);
    memory.push(await page.evaluate(() => window.atelier.state.memory));
  }
  assert.deepEqual(memory[2], memory[1]);
  assert((await picture()) === first, "다시 보면 처음과 같은 그림이다");
  assert(memory[2].textures < 40, JSON.stringify(memory[2]));

  // 코드로 만든 캐릭터를 쓰던 때의 저장본. 고친 값은 지키고 나머지는 새 기본값이 된다.
  const old = {
    styleId: 0,
    age: 24,
    height: 166,
    build: 48,
    bust: 88,
    waist: 64,
    hips: 92,
    mood: 1,
    hair: "#f7d595",
  };
  await restore({ ...old, age: 52 });
  await save();
  let now = await stored();
  assert.deepEqual(
    [now.age, now.mood, now.hair, now.tip, now.lids, now.glint, now.pose],
    [30, 1, "#f7d595", configs[0].app.colours.tip, 2, 0, 0],
  );
  await open("Hair");
  assert.equal(await picked("tip"), configs[0].app.colours.tip);
  await restore({ ...old, age: 25, height: 181 });
  await save();
  now = await stored();
  assert.deepEqual([now.age, now.height, now.ownHeight], [25, 181, true]);
  await page.getByText("Reset", { exact: true }).click();
  await save();
  now = await stored();
  assert.deepEqual(
    [now.age, now.height, now.ownHeight],
    [configs[0].defaults.age, configs[0].defaults.height, false],
  );
  await page.getByTitle("Undo").click();
  await open("Body");
  assert.equal(await page.getByLabel("Height").inputValue(), "181");
  for (let i = 0; i < 12; i++) {
    await page.getByText("Random", { exact: true }).click();
    await save();
    now = await stored();
    assert(now.age >= 13 && now.age <= 30 && "tip" in now);
    const { poses } = configs[now.styleId].app ?? configs[now.styleId];
    assert(now.pose < Object.keys(poses).length);
  }
  await ready();

  // 파일을 읽지 못하면 보던 캐릭터가 남고, 한 번 더 읽어 본 뒤 다시 시도할 수 있게 한다.
  let broken = true,
    asked = 0;
  await page.route("**/models/sailor.json", (route) => {
    asked++;
    return broken
      ? route.fulfill({ status: 200, body: "<!doctype html>" })
      : route.fallback();
  });
  await restore({ styleId: 4, age: 18, height: 172 });
  asked = 0;
  await portrait(2).click();
  const retry = page.getByText("Try again", { exact: true });
  await retry.waitFor();
  assert.equal(asked, 2);
  const kept = await page.evaluate(() => {
    const { ready, calls } = window.atelier.state;
    return { ready, calls };
  });
  assert(!kept.ready && kept.calls > 5);
  await open("Body");
  await page.getByLabel("Age", { exact: true }).press("End");
  await retry.click();
  await page.waitForFunction(() => !document.querySelector(".loading.failed"));
  await retry.waitFor();
  assert.equal(asked, 3);
  // 다른 스타일로 옮기면 알림이 사라진다.
  await portrait(3).click();
  await ready();
  assert.equal(await retry.count(), 0);
  await portrait(2).click();
  await retry.waitFor();
  broken = false;
  await retry.click();
  await ready();
  assert.equal(await page.getByLabel("Age", { exact: true }).count(), 1);
  // 연결이 끊긴 채 처음 열면 안내만 보이고, 연결되면 한 번 스스로 다시 읽는다.
  await page.addInitScript(() =>
    Object.defineProperty(navigator, "onLine", { get: () => window.linked }),
  );
  broken = true;
  await page.evaluate(() => (localStorage.princess = '{"styleId":2}'));
  await page.reload();
  await retry.waitFor();
  broken = false;
  await page.evaluate(() => {
    window.linked = true;
    dispatchEvent(new Event("online"));
  });
  await ready();
  await context.close();
}
