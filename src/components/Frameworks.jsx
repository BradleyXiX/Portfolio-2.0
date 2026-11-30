import { useEffect, useRef, useState } from "react";
import { OrbitingCircles } from "./OrbitingCircles";
import { useSectionActivity } from "../utils/useSectionActivity";

const DEFAULT_SKILLS = [
  "cplusplus",
  "csharp",
  "css3",
  "git",
  "html5",
  "javascript",
  "react",
  "tailwindcss",
  "vitejs",
  "wordpress",
].map((skill) => ({
  id: skill,
  label: skill,
  src: `/assets/logos/${skill}.svg`,
}));

export function Frameworks({
  skills = DEFAULT_SKILLS,
  className = "",
  decorative = false,
  compact = false,
}) {
  const containerRef = useRef(null);
  const [measuredWidth, setMeasuredWidth] = useState(0);
  const { shouldAnimate } = useSectionActivity(containerRef, {
    rootMargin: "100px 0px",
  });

  useEffect(() => {
    const el = containerRef.current;
    if (!el || !compact) return undefined;

    const updateWidth = () => {
      const next = Math.round(el.clientWidth);
      setMeasuredWidth((prev) => (prev === next ? prev : next));
    };
    updateWidth();

    if (typeof ResizeObserver === "undefined") {
      window.addEventListener("resize", updateWidth);
      return () => window.removeEventListener("resize", updateWidth);
    }

    const observer = new ResizeObserver(updateWidth);
    observer.observe(el);
    return () => observer.disconnect();
  }, [compact]);

  const normalizedSkills = skills.map((item, idx) =>
    typeof item === "string"
      ? { id: `${item}-${idx}`, label: item, src: `/assets/logos/${item}.svg` }
      : item
  );
  const reversedSkills = [...normalizedSkills].reverse();

  let outerRadius = 160;
  let innerRadius = 100;
  let outerIconSize = 40;
  let innerIconSize = 25;

  if (compact) {
    const effective = measuredWidth > 0 ? Math.min(measuredWidth, 240) : 210;
    outerIconSize = effective < 190 ? 24 : 28;
    innerIconSize = effective < 190 ? 18 : 20;
    outerRadius = Math.max(54, Math.floor(effective / 2 - outerIconSize / 2 - 6));
    innerRadius = Math.max(30, Math.floor(outerRadius * 0.56));
  }

  return (
    <div
      ref={containerRef}
      aria-hidden={decorative ? "true" : undefined}
      className={
        className ||
        "relative flex h-[15rem] w-full flex-col items-center justify-center"
      }
    >
      <OrbitingCircles
        iconSize={outerIconSize}
        radius={outerRadius}
        paused={!shouldAnimate}
      >
        {normalizedSkills.map((skill) => (
          <Icon
            key={skill.id}
            src={skill.src}
            alt={decorative ? "" : skill.label}
          />
        ))}
      </OrbitingCircles>
      <OrbitingCircles
        iconSize={innerIconSize}
        radius={innerRadius}
        reverse
        speed={2}
        paused={!shouldAnimate}
      >
        {reversedSkills.map((skill) => (
          <Icon
            key={skill.id}
            src={skill.src}
            alt={decorative ? "" : skill.label}
          />
        ))}
      </OrbitingCircles>
    </div>
  );
}

const Icon = ({ src, alt }) => (
  <img
    src={src}
    alt={alt}
    loading="lazy"
    decoding="async"
    className="size-full object-contain duration-200 rounded-sm hover:scale-110"
  />
);
