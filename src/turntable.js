// 회전 각도는 매 프레임 바뀌므로 React 상태가 아닌 작은 저장소에 둔다.
const SPEED = 360 / 12.6; // 초당 각도. 프레임 속도와 관계없이 한 바퀴에 12.6초.

export function createTurntable() {
  const listeners = new Set();
  let angle = 0,
    auto = false;
  const notify = () => {
    for (const listener of listeners) listener();
  };
  const wrap = (value) => ((value % 360) + 360) % 360;
  return {
    get angle() {
      return angle;
    },
    get auto() {
      return auto;
    },
    turn(value) {
      auto = false;
      angle = wrap(value);
      notify();
    },
    spin(on) {
      auto = on;
      if (!on) angle = wrap(Math.round(angle));
      notify();
    },
    advance(dt) {
      if (!auto) return;
      angle = wrap(angle + SPEED * dt);
      notify();
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
  };
}

// 정수 각도가 바뀐 순간에만 글자 한 곳을 고친다.
export function bindReadout(element, turntable) {
  const text = document.createTextNode("");
  element.append(text);
  let shown = -1;
  function update() {
    const value = Math.round(turntable.angle) % 360;
    if (value === shown) return;
    shown = value;
    text.data = value + "°";
  }
  update();
  const stop = turntable.subscribe(update);
  return () => {
    stop();
    text.remove();
  };
}
