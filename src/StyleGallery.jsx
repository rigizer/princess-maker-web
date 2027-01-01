import { memo } from "react";
import { styles } from "./customization";

// Draw each portrait from the same palette used by the 3D character.
const Portrait = memo(function Portrait({ style }) {
  const { hair, skin, dress, eyes } = style.values;
  const { name } = style;
  return (
    <svg viewBox="0 0 48 48" aria-hidden="true">
      <circle cx="24" cy="24" r="24" fill={dress} />
      <circle cx="24" cy="24" r="24" fill="#ffefd2" opacity=".28" />
      <path
        fill={hair}
        d={
          name === "sailor"
            ? "M9 31Q5 6 24 6T39 31Q24 38 9 31"
            : "M6 44Q10 35 9 23Q8 6 24 6Q40 6 39 23Q38 35 42 44"
        }
      />
      {name === "idol" && (
        <path
          fill={hair}
          d="M12 14Q0 9 2 38Q9 36 12 21M36 14Q48 9 46 38Q39 36 36 21"
        />
      )}
      {name === "elf" && (
        <path fill={skin} d="M14 24L2 18Q6 31 14 31M34 24L46 18Q42 31 34 31" />
      )}
      <path fill={dress} d="M6 48Q8 36 24 36Q40 36 42 48" />
      <path
        fill={skin}
        d="M12 23Q12 12 24 12Q36 12 36 23Q36 33 24 37Q12 33 12 23"
      />
      <path
        fill={hair}
        d={
          name === "shrine" || name === "idol"
            ? "M10 21Q11 8 24 8Q37 8 38 21H24L22 16V21Z"
            : "M10 24Q9 8 24 8Q39 8 38 24Q28 23 22 14Q19 21 10 24"
        }
      />
      {[18.5, 29.5].map((x) => (
        <g key={x}>
          <ellipse
            cx={x}
            cy="26"
            rx="2.25"
            ry="3.1"
            fill={eyes}
            stroke="#30122b"
            strokeWidth="0.8"
          />
          <circle cx={x - 0.45} cy="25" r=".94" fill="#fff" />
        </g>
      ))}
      <path
        d="M22 31Q24 33 26 31"
        stroke="#ac495c"
        fill="none"
        strokeWidth="1.1"
      />
      {name === "princess" && (
        <path
          fill="#ffda72"
          stroke="#ad753e"
          strokeWidth=".65"
          d="M16 11L14 2L21 7L24 0L27 7L34 2L32 11Z"
        />
      )}
      {name === "shrine" && (
        <path
          fill={dress}
          d="M8 19L2 7L10 9L15 6L13 19M40 19L46 7L38 9L33 6L35 19"
        />
      )}
      {name === "sailor" && (
        <path fill="#fff" d="M10 10Q24 -1 38 10L36 14Q24 10 12 14" />
      )}
      {name === "gothic" &&
        [11, 37].map((x) => (
          <g key={x}>
            <circle cx={x} cy="16" r="4" fill={dress} />
            <circle cx={x} cy="16" r="1.4" fill="#ffdc94" />
          </g>
        ))}
      <path d="M24 38L27 41L24 44L21 41Z" fill="#ffdb8f" />
    </svg>
  );
});

export const StyleGallery = memo(function StyleGallery({
  t,
  active,
  onSelect,
}) {
  const current = styles.find((item) => item.id === active);
  return (
    <div className="gallery" role="group" aria-label={t.gallery}>
      <div className="gallery-caption">
        {t.gallery}
        <strong>{t[current.name]}</strong>
      </div>
      <div className="portraits">
        {styles.map((style) => (
          <button
            key={style.id}
            data-style-id={style.id}
            aria-label={t[style.name]}
            title={t[style.name]}
            aria-pressed={active === style.id}
            onClick={() => onSelect(style.id)}
          >
            {style.portrait ? (
              <img src={style.portrait} alt="" />
            ) : (
              <Portrait style={style} />
            )}
          </button>
        ))}
      </div>
    </div>
  );
});
