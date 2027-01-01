import * as T from "three";
import { createPrincess } from "./model";
import { disposeModel } from "./merge";
import { createQuality } from "./quality";
import { createMeter } from "./meter";
import { find, preset, styles } from "./customization";

// 그래픽 메모리와 일반 메모리에 남겨 둘 캐릭터 수
const WARM = 2,
  KEPT = 3;
const AGAIN = 1500; // 읽지 못한 파일을 스스로 다시 읽기까지의 시간(ms)
const query = new URLSearchParams(location.search);

// 코드로 만드는 캐릭터. 좌표계의 y축이 아래를 향하고 머리 위치가 고정된다.
function sculpt(settings) {
  const object = createPrincess(settings);
  object.scale.y = -settings.height / 166;
  return {
    object,
    frame(zoom, w, h, insets, view) {
      // Fit the elbows at the default framing, then let close-ups crop the arms.
      view.top = 0.57;
      view.span = zoom * Math.max(1, (5.38 * h) / (6.95 * w));
    },
    update(dt, angle) {
      object.rotation.y = T.MathUtils.degToRad(angle);
      return false;
    },
    dispose: () => disposeModel(object),
  };
}

// React 바깥에서 장면과 렌더 루프를 관리한다. 움직임이 없으면 루프가 멈춘다.
export function createViewer(canvas, turntable, onLoading, onAgeable) {
  const renderer = new T.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: true,
    stencil: true, // 앞머리 그림자를 얼굴 안에만 그린다.
  });
  const camera = new T.OrthographicCamera(-3, 3, 3, -3, 0.1, 80),
    scene = new T.Scene();
  camera.position.z = 20;
  scene.add(new T.HemisphereLight(0xfff2f3, 0xffcee6, 1.96));
  for (const [x, y, z, color, power] of [
    [-3, 4, 7, 0xfff5ef, 1.67],
    [4, 4, -3, 0xffa0ce, 3.1],
    [-3, 2, -3, 0xb7abff, 3.5],
  ]) {
    const light = new T.DirectionalLight(color, power);
    light.position.set(x, y, z);
    scene.add(light);
  }
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const meter = query.has("fps") ? createMeter(canvas.parentElement) : null;
  const view = { top: 0, span: 1 }, // 지금 비추는 범위
    goal = { top: 0, span: 1 }, // 다가갈 범위
    from = { top: 0, span: 1 },
    insets = { top: 0, bottom: 0 };
  const pinned = /^\d$/.test(query.get("quality"))
    ? +query.get("quality")
    : null;
  const glow = canvas.parentElement.querySelector(".glow");
  let quality = createQuality(devicePixelRatio, pinned),
    density = devicePixelRatio;
  let settings,
    zoom = 6.95,
    shot = "near",
    glide = 1, // 시점을 옮기는 정도. 1이면 다 옮긴 상태
    actor = null,
    shown = null, // 화면에 있는 스타일의 번호
    edited = false,
    resized = true,
    width = 0,
    height = 0,
    request = 0,
    last = 0,
    sharpen = 0,
    sharp = false,
    lit = "",
    prefetching = false,
    closed = false;
  const rigs = new Map(), // 읽은 모델. 마지막에 본 것이 뒤에 온다.
    warm = new Set(), // 그래픽 메모리에 올라가 있는 모델
    opening = new Set(),
    failed = new Set(), // 읽지 못한 스타일. 보던 캐릭터를 그대로 둔다.
    retried = new Set(); // 스스로 한 번 더 시도한 스타일

  function wake() {
    if (request || closed || document.hidden) return;
    clearTimeout(sharpen);
    if (sharp) {
      sharp = false;
      resized = true;
    }
    request = requestAnimationFrame(tick);
  }

  function show(next) {
    const previous = actor;
    actor = next;
    shown = next ? settings.styleId : null;
    if (previous) scene.remove(previous.object);
    previous?.hide?.();
    next?.show?.();
    if (next) scene.add(next.object);
    next?.setOutline?.(quality.current.outline);
    return previous;
  }

  // 모델을 읽고 그릴 준비를 마친다. 그동안 화면에는 보던 캐릭터가 남는다.
  async function open(style) {
    const { id } = style;
    opening.add(id);
    try {
      let rig = rigs.get(id);
      if (!rig) {
        const { openCharacter } = await import("./characters/index.js");
        rig = await openCharacter(style);
        if (closed) return rig.dispose();
        rigs.set(id, rig);
        rig.apply(settings.styleId === id ? settings : preset(id));
        // 첫 프레임이 끊기지 않도록 셰이더를 먼저 준비한다.
        scene.add(rig.object);
        const ready = renderer.compileAsync(scene, camera);
        scene.remove(rig.object);
        await ready;
        onAgeable(id, rig.ageable);
        retried.delete(id);
      }
      // 보던 캐릭터의 움직임이 멎지 않게 텍스처를 나눠 올린다.
      if (actor)
        for (const texture of rig.textures()) {
          await new Promise((done) => setTimeout(done, 16));
          if (closed) return;
          renderer.initTexture(texture);
        }
      warm.add(rig);
    } catch (error) {
      if (closed) return;
      console.warn("캐릭터를 불러오지 못했습니다.", style.name, error);
      rigs.get(id)?.dispose();
      rigs.delete(id);
      // 연결이 끊겨 있으면 돌아왔을 때, 아니면 잠시 뒤에 한 번만 스스로 다시 읽는다.
      if (navigator.onLine && !retried.has(id)) {
        retried.add(id);
        await new Promise((done) => setTimeout(done, AGAIN));
        if (closed) return;
      } else failed.add(id);
    } finally {
      opening.delete(id);
    }
    // 기다리는 동안 다른 스타일로 옮겼다면 지금 화면을 그대로 둔다.
    if (settings.styleId === id) {
      edited = true;
      wake();
    } else tidy();
  }

  // 오래 보지 않은 모델부터 메모리에서 내린다.
  function tidy() {
    [...rigs].reverse().forEach(([id, rig], i) => {
      if (rig === actor || opening.has(id)) return;
      if (i >= WARM && warm.delete(rig)) rig.release();
      if (i >= KEPT) {
        rig.dispose();
        rigs.delete(id);
      }
    });
  }

  // 화면이 한가할 때 나머지 모델 파일을 미리 받는다. 데이터 절약 중에는 받지 않는다.
  function prepare() {
    const { saveData, effectiveType = "4g" } = navigator.connection ?? {};
    if (prefetching || saveData || effectiveType !== "4g") return;
    prefetching = true;
    const idle = window.requestIdleCallback ?? ((run) => setTimeout(run, 500));
    const rest = styles.filter(({ id, authored }) => authored && id !== shown);
    const next = () =>
      idle(async () => {
        const style = rest.shift();
        if (!style || closed) return;
        try {
          const { prefetch } = await import("./characters/index.js");
          if (!rigs.has(style.id) && !opening.has(style.id))
            await prefetch(style.name);
        } catch {
          // 고를 때 다시 받는다.
        }
        next();
      });
    setTimeout(next, 4000);
  }

  function rebuild() {
    edited = false;
    const style = find(settings.styleId);
    if (!style.authored) {
      onLoading(false);
      // 새 모델을 그린 뒤 이전 모델을 버려야 컴파일한 셰이더가 재사용된다.
      const previous = show(sculpt(settings));
      if (previous?.authored) tidy();
      return previous;
    }
    if (failed.has(style.id)) return void onLoading("failed");
    const rig = rigs.get(style.id);
    if (!warm.has(rig)) {
      onLoading(actor ? "next" : "first");
      if (!opening.has(style.id)) open(style);
      return;
    }
    onLoading(false);
    rig.apply(settings);
    if (actor === rig) return;
    rigs.delete(style.id);
    rigs.set(style.id, rig);
    retire(show(rig));
    tidy();
    prepare();
  }
  // 모델 파일로 만든 캐릭터는 tidy가 정리한다.
  function retire(previous) {
    if (!previous?.authored) previous?.dispose();
  }

  function fit() {
    const ratio = sharp ? quality.levels[0].ratio : quality.current.ratio;
    renderer.setPixelRatio(ratio);
    renderer.setSize(width, height, false);
    resized = false;
  }

  // 발밑의 빛과 등 뒤의 은은한 빛을 모델의 위치와 크기에 맞춘다.
  function light(on) {
    if (!glow) return;
    const scale = height / view.span / 100,
      next = on
        ? `translate(${(width / 2).toFixed(1)}px,${((view.top * height) / view.span).toFixed(1)}px) scale(${scale.toFixed(4)})`
        : "";
    if (next === lit) return;
    lit = next;
    glow.style.opacity = on ? 1 : 0;
    if (on) glow.style.transform = next;
  }

  // 지금 보이는 범위에서 새 구도로 부드럽게 옮긴다.
  function move() {
    if (actor && !edited) {
      from.top = view.top;
      from.span = view.span;
      glide = reducedMotion.matches ? 1 : 0;
    }
    wake();
  }

  function draw() {
    if (!width || !height) return;
    if (resized) fit();
    if (actor) {
      actor.frame(zoom, width, height, insets, goal, shot);
      const t = glide * glide * (3 - 2 * glide);
      view.top = T.MathUtils.lerp(from.top, goal.top, t);
      view.span = T.MathUtils.lerp(from.span, goal.span, t);
      actor.setPixelSize?.(view.span / height / renderer.getPixelRatio());
      light(!!actor.authored);
      camera.top = view.top;
      camera.bottom = view.top - view.span;
      camera.left = (-view.span * width) / height / 2;
      camera.right = -camera.left;
      camera.updateProjectionMatrix();
    }
    renderer.render(scene, camera);
  }

  function tick(now) {
    // turntable.advance()도 wake()를 부른다. 그리는 동안 request를 비워 두면
    // 예약이 프레임마다 두 배로 늘어나므로 끝에서 한 번만 다시 예약한다.
    const started = performance.now();
    const interval = last ? now - last : 0;
    last = now;
    // 오래 멈췄다 돌아와도 회전이 건너뛰지 않게 한다.
    const dt = Math.min(interval / 1000, 0.25);
    let previous = null;
    const swapped = edited;
    if (edited) previous = rebuild();
    turntable.advance(dt);
    const moving = actor?.update(dt, turntable.angle, reducedMotion.matches);
    if (previous || !actor) glide = 1;
    else if (glide < 1) glide = Math.min(1, glide + dt / 0.5);
    draw();
    if (previous) retire(previous);
    if (interval && !swapped) {
      if (quality.sample(interval)) {
        resized = true;
        actor?.setOutline?.(quality.current.outline);
      }
      meter?.frame(
        interval,
        performance.now() - started,
        renderer.info.render,
        renderer.getPixelRatio(),
      );
    } else quality.reset();
    request = 0;
    if (turntable.auto || moving || edited || glide < 1)
      request = requestAnimationFrame(tick);
    else {
      last = 0;
      quality.reset();
      meter?.idle();
      // 멈춘 화면은 프레임 여유가 있으므로 원래 해상도로 한 번 더 그린다.
      if (quality.level > 0 && !sharp)
        sharpen = setTimeout(() => {
          sharp = resized = true;
          draw();
        }, 250);
    }
  }

  function retry() {
    failed.delete(settings.styleId);
    edited = true;
    wake();
  }
  function online() {
    const { styleId } = settings;
    if (!failed.has(styleId) || retried.has(styleId)) return;
    retried.add(styleId);
    retry();
  }

  function measure() {
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    const box = canvas.getBoundingClientRect(),
      dock = canvas.parentElement.querySelector(".dock");
    insets.top = Math.max(10, height * 0.035);
    insets.bottom = dock
      ? Math.max(0, box.bottom - dock.getBoundingClientRect().top) + 8
      : 0;
    if (devicePixelRatio !== density) {
      density = devicePixelRatio;
      quality = createQuality(density, pinned);
    }
    resized = true;
    clearTimeout(sharpen);
    // 크기를 바꾸면 캔버스가 지워진다. 같은 프레임 안에 다시 그려 깜박임을 막는다.
    if (actor && !edited) draw();
    wake();
  }

  function visibility() {
    cancelAnimationFrame(request);
    request = last = 0;
    quality.reset();
    meter?.reset();
    wake();
  }

  const observer = new ResizeObserver(measure);
  observer.observe(canvas);
  const unsubscribe = turntable.subscribe(wake);
  document.addEventListener("visibilitychange", visibility);
  reducedMotion.addEventListener("change", wake);
  addEventListener("online", online);
  canvas.addEventListener("webglcontextrestored", wake);
  const viewer = {
    retry,
    setSettings(next) {
      // 다시 고른 스타일은 새로 읽어 본다.
      if (next.styleId !== settings?.styleId) failed.delete(next.styleId);
      settings = next;
      edited = true;
      wake();
    },
    setCamera(nextShot, nextZoom) {
      shot = nextShot;
      zoom = nextZoom;
      move();
    },
    // 회전을 시작하면 화면의 평균 fps를 처음부터 다시 잰다.
    resetMeter: () => meter?.reset(),
    dispose() {
      closed = true;
      cancelAnimationFrame(request);
      clearTimeout(sharpen);
      observer.disconnect();
      unsubscribe();
      document.removeEventListener("visibilitychange", visibility);
      reducedMotion.removeEventListener("change", wake);
      removeEventListener("online", online);
      canvas.removeEventListener("webglcontextrestored", wake);
      meter?.dispose();
      retire(show(null));
      for (const rig of rigs.values()) rig.dispose();
      renderer.dispose();
      if (window.atelier === viewer) delete window.atelier;
    },
    get state() {
      return {
        awake: request !== 0 || opening.size > 0,
        authored: !!actor?.authored && shown === settings.styleId,
        ratio: renderer.getPixelRatio(),
        level: quality.level,
        memory: { ...renderer.info.memory },
        programs: renderer.info.programs.length,
        calls: renderer.info.render.calls,
        frames: renderer.info.render.frame,
        rig: (actor?.authored ? actor : [...rigs.values()].at(-1))?.inspect(),
        camera,
      };
    },
  };
  // 자동 테스트와 성능 확인용. 일반 접속에서는 노출하지 않는다.
  if (query.has("fps") || query.has("debug")) window.atelier = viewer;
  return viewer;
}
