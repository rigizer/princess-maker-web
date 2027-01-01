import {
  memo,
  useCallback,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { createRoot } from "react-dom/client";
import {
  Dices,
  RotateCcw,
  Globe,
  Bookmark,
  ChevronLeft,
  ChevronRight,
  Undo2,
  Redo2,
  Plus,
  Minus,
  Orbit,
  Check,
  ChevronDown,
  MoonStar,
} from "lucide-react";
import { Stage } from "./Stage";
import { bindReadout, createTurntable } from "./turntable";
import "@fontsource/great-vibes/latin-400.css";

import "./style.css";
import { StyleGallery } from "./StyleGallery";
import {
  languages,
  change,
  named,
  offered,
  range,
  shots,
  find,
  label,
  tabs,
  preset,
  randomize,
  restore,
} from "./customization";
const Sky = memo(function Sky() {
  return (
    <div className="sky">
      <svg viewBox="-300 -300 600 600">
        {[211, 219, 262, 267, 287].map((r) => (
          <circle key={r} r={r} />
        ))}
        {Array.from({ length: 48 }, (_, i) => (
          <g key={i} transform={"rotate(" + i * 7.5 + ")"}>
            <path d="M0 -263V-251" />
            {i % 4 === 0 ? (
              <>
                <path
                  d="M0 -290 Q3 -267 14 -265 Q2 -263 0 -240 Q-2 -263 -14 -265 Q-3 -267 0 -290Z"
                  fill="#ffdfa8"
                />
                <path d="M0 -248 Q27 -214 62 -233L0 -184L-62 -233Q-27 -214 0 -248" />
              </>
            ) : (
              <circle cy="-279" r="1" />
            )}
          </g>
        ))}
      </svg>
      {Array.from({ length: 150 }, (_, i) => (
        <i
          key={i}
          style={{
            left: ((i * 61.803) % 100) + "%",
            top: ((i * i * 17.37) % 100) + "%",
            fontSize: i % 8 ? 4 + (i % 4) : 14 + (i % 11),
            opacity: 0.32 + (i % 6) * 0.12,
          }}
        >
          ✦
        </i>
      ))}
    </div>
  );
});
function Readout({ turntable }) {
  const element = useRef();
  useLayoutEffect(() => bindReadout(element.current, turntable), [turntable]);
  return <span className="angle" ref={element} />;
}
// 슬라이더를 끄는 동안 화면 전체를 다시 그리지 않도록 조작부를 나눠 둔다.
// 처리 함수가 늘 최신 상태를 보면서도 같은 함수로 남아야 memo가 듣는다.
function useHandler(handler) {
  const latest = useRef(handler);
  useLayoutEffect(() => {
    latest.current = handler;
  });
  return useCallback((...values) => latest.current(...values), []);
}
const Header = memo(function Header({ t, lang, saved, onLang, onSave }) {
  return (
    <header>
      <div className="brand">
        <MoonStar />{" "}
        <div>
          Luna Atelier<small>PRINCESS MAKER</small>
        </div>
      </div>
      <div className="actions">
        <label>
          <Globe />
          {t.name}
          <ChevronDown />
          <select
            aria-label={t.language}
            value={lang}
            onChange={(e) => onLang(e.target.value)}
          >
            {Object.entries(languages).map(([k, v]) => (
              <option key={k} value={k}>
                {v.name}
              </option>
            ))}
          </select>
        </label>
        <button className="primary" onClick={onSave}>
          {saved ? <Check /> : <Bookmark />}
          {saved ? t.saved : t.save}
        </button>
      </div>
    </header>
  );
});
const Dock = memo(function Dock({
  t,
  first,
  last,
  auto,
  turntable,
  onStep,
  onTurn,
  onSpin,
  onZoom,
}) {
  return (
    <div className="dock">
      <div>
        <button title={t.undo} disabled={first} onClick={() => onStep(-1)}>
          <Undo2 />
        </button>
        <button title={t.redo} disabled={last} onClick={() => onStep(1)}>
          <Redo2 />
        </button>
      </div>
      <div>
        <button onClick={() => onTurn(turntable.angle - 30)} aria-label="-30°">
          <ChevronLeft />
        </button>
        <button className={auto ? "on" : ""} title={t.spin} onClick={onSpin}>
          <Orbit />
          <Readout turntable={turntable} />
        </button>
        <button onClick={() => onTurn(turntable.angle + 30)} aria-label="+30°">
          <ChevronRight />
        </button>
      </div>
      <div>
        <button title={t.zoom + " −"} onClick={() => onZoom(1.5)}>
          <Minus />
        </button>
        <button title={t.zoom + " +"} onClick={() => onZoom(-1.5)}>
          <Plus />
        </button>
      </div>
    </div>
  );
});
const Tabs = memo(function Tabs({ t, tab, onOpen }) {
  return (
    <nav>
      {tabs.map(([key, Symbol], i) => (
        <button
          key={key}
          className={tab === i ? "active" : ""}
          onClick={() => onOpen(i)}
        >
          <Symbol />
          {t[key]}
        </button>
      ))}
    </nav>
  );
});
const Field = memo(function Field({
  t,
  styleId,
  k,
  v,
  onGrab,
  onSlide,
  onPick,
}) {
  const a = range(styleId, k),
    slider = typeof a[0] === "number";
  return (
    <div className="field">
      <div>
        {t[k]}
        {slider && (
          <output>
            {v}
            {["height", "bust", "waist", "hips", "arm"].includes(k)
              ? " cm"
              : ""}
          </output>
        )}
      </div>
      {slider ? (
        <input
          aria-label={t[k]}
          type="range"
          min={a[0]}
          max={a[1]}
          value={v}
          style={{
            "--percent": (100 * (v - a[0])) / (a[1] - a[0]) + "%",
          }}
          onPointerDown={onGrab}
          onKeyDown={onGrab}
          onChange={(e) => onSlide(k, +e.target.value)}
        />
      ) : (
        <div className="palette" data-field={k}>
          {a.map((color, i) => {
            const choice = named(k) ? i : color;
            return (
              <button
                key={color}
                title={label(t, styleId, k, color) || color}
                className={choice === v ? "selected" : ""}
                style={{ background: color }}
                onClick={() => onPick(k, choice)}
              >
                {label(t, styleId, k, color)}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
});
const Footer = memo(function Footer({ t, onReset, onRandom }) {
  return (
    <footer>
      <button onClick={onReset}>
        <RotateCcw />
        {t.reset}
      </button>
      <button onClick={onRandom}>
        <Dices />
        {t.random}
      </button>
    </footer>
  );
});
function App() {
  const [lang, setLang] = useState(
    localStorage.lang in languages ? localStorage.lang : "ko",
  );
  const t = useMemo(() => ({ ...languages.en, ...languages[lang] }), [lang]);
  const [tab, select] = useState(0),
    [turntable] = useState(createTurntable),
    [zoom, setZoom] = useState(6.95),
    [shot, setShot] = useState("near"),
    [auto, spin] = useState(false),
    // 나이를 바꿀 수 없는 모델이거나 파일을 읽지 못한 스타일. 불러온 뒤에 확정된다.
    [fixed, setFixed] = useState({});
  const [history, set] = useState(() => [restore(localStorage.princess)]),
    [index, go] = useState(0);
  const p = history[index],
    [title, Icon, keys] = tabs[tab];
  const [snapshot, saveSnapshot] = useState(() => localStorage.princess);
  const saved = JSON.stringify(p) === snapshot;

  const sliding = useRef(false);
  const ageable = (id) => find(id).authored && !fixed[id];
  const setAgeable = useHandler((id, yes) =>
    setFixed((old) => (!!old[id] === !yes ? old : { ...old, [id]: !yes })),
  );
  function edit(next, continuous = false) {
    if (continuous && sliding.current) {
      set((old) => [...old.slice(0, -1), next]);
      return;
    }
    sliding.current = continuous;
    const list = [...history.slice(0, index + 1), next].slice(-100);
    set(list);
    go(list.length - 1);
  }
  // 탭을 누르면 고치는 부분이 잘 보이는 구도로 옮긴다.
  const open = useHandler((i) => {
    select(i);
    setShot(shots[i]);
    if (find(p.styleId).authored) setZoom(6.95);
  });
  const rotate = useHandler((value) => {
    spin(false);
    turntable.turn(value);
  });
  const toggle = useHandler(() => {
    turntable.spin(!auto);
    spin(!auto);
  });
  const step = useHandler((by) => go(index + by));
  const magnify = useHandler((by) =>
    setZoom(Math.min(16, Math.max(3, zoom + by))),
  );
  const save = useHandler(() => {
    localStorage.princess = JSON.stringify(p);
    saveSnapshot(localStorage.princess);
  });
  const choose = useHandler((id) => edit(preset(id)));
  const grab = useHandler(() => {
    sliding.current = false;
  });
  const slide = useHandler((k, value) => edit(change(p, k, value), true));
  const pick = useHandler((k, choice) => {
    edit({ ...p, [k]: choice });
    // 자세는 손이 보이는 구도에서, 표정은 얼굴 가까이에서 고른다.
    if (k === "pose") setShot("near");
    if (k === "mood") setShot("bust");
  });
  const reset = useHandler(() => {
    edit(preset(p.styleId));
    rotate(0);
    setZoom(6.95);
    setShot("near");
  });
  const random = useHandler(() => edit(randomize(ageable)));
  useEffect(() => {
    document.documentElement.lang = lang;
    localStorage.lang = lang;
  }, [lang]);
  return (
    <main>
      <Sky />
      <Header t={t} lang={lang} saved={saved} onLang={setLang} onSave={save} />
      <section>
        <Stage
          settings={p}
          zoom={zoom}
          shot={shot}
          turntable={turntable}
          onTurn={rotate}
          loadingText={t.loading}
          onAgeable={setAgeable}
        />
        <Dock
          t={t}
          first={!index}
          last={index === history.length - 1}
          auto={auto}
          turntable={turntable}
          onStep={step}
          onTurn={rotate}
          onSpin={toggle}
          onZoom={magnify}
        />
      </section>
      <Tabs t={t} tab={tab} onOpen={open} />
      <aside>
        <StyleGallery t={t} active={p.styleId} onSelect={choose} />
        <h2>
          <Icon />
          {t[title]}
          <span>✧</span>
        </h2>
        <article key={title}>
          {keys.split(" ").map((k) => {
            if (!offered(p, k)) return null;
            // 모델 파일이 있어야 하는 항목은 불러온 모델이 지원할 때만 보여 준다.
            if (
              !ageable(p.styleId) &&
              find(p.styleId).authored &&
              ["age", "tip", "lids", "glint", "pose"].includes(k)
            )
              return null;
            return (
              <Field
                key={k}
                t={t}
                styleId={p.styleId}
                k={k}
                v={p[k]}
                onGrab={grab}
                onSlide={slide}
                onPick={pick}
              />
            );
          })}
        </article>
        <Footer t={t} onReset={reset} onRandom={random} />
      </aside>
    </main>
  );
}
createRoot(document.getElementById("root")).render(<App />);
