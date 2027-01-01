import { memo } from "react";
import { styles } from "./customization";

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
            <img src={style.portrait} alt="" />
          </button>
        ))}
      </div>
    </div>
  );
});
