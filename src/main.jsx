import React, { useState, useEffect, useLayoutEffect, useRef } from "react";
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
  styles,
  tabs,
  preset,
  randomize,
  restore,
} from "./customization";
const Sky = React.memo(function Sky() {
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
function App() {
  const [lang, setLang] = useState(
    localStorage.lang in languages ? localStorage.lang : "ko",
  );
  const t = { ...languages.en, ...languages[lang] };
  const [tab, select] = useState(0),
    [turntable] = useState(createTurntable),
    [zoom, setZoom] = useState(6.95),
    [shot, setShot] = useState("near"),
    [auto, spin] = useState(false),
    // 나이 변형이 있는 프린세스 모델을 쓸 수 있는지. 불러온 뒤에 확정된다.
    [ageable, setAgeable] = useState(true);
  const [history, set] = useState(() => [restore(localStorage.princess)]),
    [index, go] = useState(0);
  const p = history[index],
    [title, Icon, keys] = tabs[tab];
  const [snapshot, saveSnapshot] = useState(() => localStorage.princess);
  const saved = JSON.stringify(p) === snapshot;

  const sliding = useRef(false);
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
  function open(i) {
    select(i);
    setShot(shots[i]);
    if (styles.find(({ id }) => id === p.styleId).age) setZoom(6.95);
  }
  function rotate(value) {
    spin(false);
    turntable.turn(value);
  }
  useEffect(() => {
    document.documentElement.lang = lang;
    localStorage.lang = lang;
  }, [lang]);
  return (
    <main>
      <Sky />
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
              onChange={(e) => setLang(e.target.value)}
            >
              {Object.entries(languages).map(([k, v]) => (
                <option key={k} value={k}>
                  {v.name}
                </option>
              ))}
            </select>
          </label>
          <button
            className="primary"
            onClick={() => {
              localStorage.princess = JSON.stringify(p);
              saveSnapshot(localStorage.princess);
            }}
          >
            {saved ? <Check /> : <Bookmark />}
            {saved ? t.saved : t.save}
          </button>
        </div>
      </header>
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
        <div className="dock">
          <div>
            <button
              title={t.undo}
              disabled={!index}
              onClick={() => go(index - 1)}
            >
              <Undo2 />
            </button>
            <button
              title={t.redo}
              disabled={index === history.length - 1}
              onClick={() => go(index + 1)}
            >
              <Redo2 />
            </button>
          </div>
          <div>
            <button
              onClick={() => rotate(turntable.angle - 30)}
              aria-label="-30°"
            >
              <ChevronLeft />
            </button>
            <button
              className={auto ? "on" : ""}
              title={t.spin}
              onClick={() => {
                turntable.spin(!auto);
                spin(!auto);
              }}
            >
              <Orbit />
              <Readout turntable={turntable} />
            </button>
            <button
              onClick={() => rotate(turntable.angle + 30)}
              aria-label="+30°"
            >
              <ChevronRight />
            </button>
          </div>
          <div>
            <button
              title={t.zoom + " −"}
              onClick={() => setZoom(Math.min(16, zoom + 1.5))}
            >
              <Minus />
            </button>
            <button
              title={t.zoom + " +"}
              onClick={() => setZoom(Math.max(3, zoom - 1.5))}
            >
              <Plus />
            </button>
          </div>
        </div>
      </section>
      <nav>
        {tabs.map(([key, Symbol], i) => (
          <button
            key={key}
            className={tab === i ? "active" : ""}
            onClick={() => open(i)}
          >
            <Symbol />
            {t[key]}
          </button>
        ))}
      </nav>
      <aside>
        <StyleGallery
          t={t}
          active={p.styleId}
          onSelect={(id) => edit(preset(id))}
        />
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
              !ageable &&
              styles.find(({ id }) => id === p.styleId).age &&
              ["age", "tip", "lids", "glint", "pose"].includes(k)
            )
              return null;
            const a = range(p.styleId, k),
              v = p[k],
              slider = typeof a[0] === "number";
            return (
              <div className="field" key={k}>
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
                    onPointerDown={() => (sliding.current = false)}
                    onKeyDown={() => (sliding.current = false)}
                    onChange={(e) => edit(change(p, k, +e.target.value), true)}
                  />
                ) : (
                  <div className="palette" data-field={k}>
                    {a.map((color, i) => {
                      const choice = named(k) ? i : color;
                      return (
                        <button
                          key={color}
                          title={t[color] || color}
                          className={choice === v ? "selected" : ""}
                          style={{ background: color }}
                          onClick={() => {
                            edit({ ...p, [k]: choice });
                            // 자세는 손이 보이는 구도에서, 표정은 얼굴 가까이에서 고른다.
                            if (k === "pose") setShot("near");
                            if (k === "mood") setShot("bust");
                          }}
                        >
                          {t[color]}
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
        </article>
        <footer>
          <button
            onClick={() => {
              edit(preset(p.styleId));
              rotate(0);
              setZoom(6.95);
              setShot("near");
            }}
          >
            <RotateCcw />
            {t.reset}
          </button>
          <button onClick={() => edit(randomize(ageable))}>
            <Dices />
            {t.random}
          </button>
        </footer>
      </aside>
    </main>
  );
}
createRoot(document.getElementById("root")).render(<App />);
