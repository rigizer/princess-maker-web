import * as T from "three";
import { createPrincess } from "./model";
import { disposeModel } from "./merge";
import { createQuality } from "./quality";
import { createMeter } from "./meter";
import { fields, isMinor } from "./customization";

const PRINCESS = 4;
const query = new URLSearchParams(location.search);

// 코드로 만든 모델의 나이는 20세부터다. 그보다 어린 프린세스를 모델 파일 없이
// 보여 줄 때는 가슴과 엉덩이를 가장 곧은 값으로 둔다.
function adapt(settings) {
  if (settings.age >= fields.age[0]) return settings;
  const next = { ...settings, age: fields.age[0] };
  if (isMinor(settings)) {
    next.bust = fields.bust[0];
    next.hips = fields.hips[0];
  }
  return next;
}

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
    rig = null, // 한 번 읽은 프린세스 모델
    opening = null,
    missing = false,
    edited = false,
    resized = true,
    width = 0,
    height = 0,
    request = 0,
    last = 0,
    sharpen = 0,
    sharp = false,
    lit = "",
    closed = false;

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
    if (previous) scene.remove(previous.object);
    if (next) scene.add(next.object);
    next?.setOutline?.(quality.current.outline);
    return previous;
  }

  function open() {
    onLoading(true);
    opening ??= import("./princess/index.js")
      .then((module) => module.openPrincess())
      .then(async (loaded) => {
        // 첫 프레임이 끊기지 않도록 셰이더를 먼저 준비한다.
        loaded.apply(settings);
        scene.add(loaded.object);
        const ready = renderer.compileAsync(scene, camera);
        scene.remove(loaded.object);
        await ready;
        if (closed) loaded.dispose();
        else {
          rig = loaded;
          onAgeable(rig.ageable);
        }
      })
      .catch((error) => {
        console.warn("프린세스 모델 대신 기본 모델을 표시합니다.", error);
        missing = true;
        if (!closed) onAgeable(false);
      })
      .finally(() => {
        opening = null;
        if (closed) return;
        onLoading(false);
        // 기다리는 동안 다른 스타일로 옮겼다면 지금 화면을 그대로 둔다.
        if (settings.styleId !== PRINCESS) return;
        edited = true;
        wake();
      });
  }

  function rebuild() {
    edited = false;
    const authored = settings.styleId === PRINCESS && !missing;
    if (authored && !rig) {
      retire(show(null));
      open();
      return;
    }
    if (!authored || opening) onLoading(false);
    if (authored) {
      rig.apply(settings);
      if (actor !== rig) retire(show(rig));
      return;
    }
    // 새 모델을 그린 뒤 이전 모델을 버려야 컴파일한 셰이더가 재사용된다.
    return show(sculpt(adapt(settings)));
  }
  function retire(previous) {
    if (previous && previous === rig) rig.release();
    else previous?.dispose();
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
      light(actor === rig);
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
  canvas.addEventListener("webglcontextrestored", wake);
  const viewer = {
    setSettings(next) {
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
      canvas.removeEventListener("webglcontextrestored", wake);
      meter?.dispose();
      const previous = show(null);
      if (previous !== rig) previous?.dispose();
      rig?.dispose();
      renderer.dispose();
      if (window.atelier === viewer) delete window.atelier;
    },
    get state() {
      return {
        awake: request !== 0 || opening !== null,
        authored: !!rig && actor === rig,
        ratio: renderer.getPixelRatio(),
        level: quality.level,
        memory: { ...renderer.info.memory },
        programs: renderer.info.programs.length,
        calls: renderer.info.render.calls,
        frames: renderer.info.render.frame,
        rig: rig?.inspect(),
        camera,
      };
    },
  };
  // 자동 테스트와 성능 확인용. 일반 접속에서는 노출하지 않는다.
  if (query.has("fps") || query.has("debug")) window.atelier = viewer;
  return viewer;
}
