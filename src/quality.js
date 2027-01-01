// 실측 프레임 간격으로 해상도와 외곽선을 조절한다. 화면 주사율이 60Hz를 넘어도
// 프레임을 제한하지 않으며, 60fps를 지키지 못할 때만 단계를 내린다.
const WINDOW = 600; // ms. 주사율이 달라도 같은 시간 동안 지켜본다.
const SLOW = 17.5, // 평균이 이보다 길면 60fps 미달
  STRUGGLING = 25, // 40fps 미만이면 두 단계를 한꺼번에 내린다.
  FAST = 17.1;
const HITCH = 100; // 한 번뿐인 긴 멈춤은 화질 문제로 보지 않는다.
const PATIENCE = 6; // 단계를 올리기 전에 연속으로 통과해야 하는 횟수

export function qualityLevels(dpr) {
  const full = Math.min(Math.max(dpr, 1), 2);
  const levels = [{ ratio: full, outline: true }];
  for (const ratio of [1.7, 1.4])
    if (ratio < full) levels.push({ ratio, outline: true });
  for (const ratio of [1.4, 1.15, 1])
    if (ratio <= full) levels.push({ ratio, outline: false });
  return levels;
}

// pinned를 주면 측정값과 관계없이 한 단계에 고정한다(?quality=0은 최고 화질).
export function createQuality(dpr, pinned = null) {
  const levels = qualityLevels(dpr);
  let level = pinned === null ? 0 : Math.min(pinned, levels.length - 1),
    frames = 0,
    total = 0,
    good = 0,
    patience = PATIENCE,
    sinceRaise = Infinity,
    baseline = 0,
    frozen = 0,
    hitched = false;
  const clear = () => {
    frames = total = 0;
  };
  return {
    levels,
    get level() {
      return level;
    },
    get current() {
      return levels[level];
    },
    // 정지 뒤 첫 간격이나 모델 교체 직후의 간격은 넣지 않는다.
    reset: clear,
    // 단계가 바뀌면 true를 돌려준다.
    sample(ms) {
      if (pinned !== null) return false;
      const isolated = ms > HITCH && !hitched;
      hitched = ms > HITCH;
      if (isolated) return false;
      total += ms;
      frames++;
      if (total < WINDOW) return false;
      const mean = total / frames;
      clear();
      if (frozen > 0) return (frozen--, false);
      sinceRaise++;
      if (mean > SLOW) {
        good = 0;
        // 방금 올린 단계가 버거웠다면 다음에는 두 배 더 지켜본 뒤 올린다.
        if (sinceRaise < 12) patience = Math.min(patience * 2, 96);
        sinceRaise = Infinity;
        if (level === 0) baseline = mean;
        if (level < levels.length - 1) {
          level = Math.min(
            level + (mean > STRUGGLING ? 2 : 1),
            levels.length - 1,
          );
          return true;
        }
        // 저전력 모드의 30fps 제한처럼 화질을 낮춰도 그대로라면 원래 화질로 둔다.
        if (baseline && mean > baseline * 0.92) {
          level = 0;
          frozen = 90;
          return true;
        }
        return false;
      }
      if (mean > FAST) return ((good = 0), false);
      if (!level || ++good < patience) return false;
      good = 0;
      level--;
      sinceRaise = 0;
      return true;
    },
  };
}

// 가장 짧은 축의 프레임 간격으로 화면 주사율을 추정한다.
const rates = [30, 48, 50, 60, 72, 75, 90, 100, 120, 144, 165, 240];
export function estimateRefresh(sorted) {
  if (!sorted.length) return 0;
  const rate = 1000 / sorted[Math.floor((sorted.length - 1) * 0.25)];
  const near = rates.reduce((a, b) =>
    Math.abs(b - rate) < Math.abs(a - rate) ? b : a,
  );
  return Math.abs(near - rate) < near * 0.07 ? near : Math.round(rate);
}
