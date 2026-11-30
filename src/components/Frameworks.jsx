import { useRef } from "react";
import { OrbitingCircles } from "./OrbitingCircles";
import { useSectionActivity } from "../utils/useSectionActivity";

const SKILLS = [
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
];

const REVERSED_SKILLS = [...SKILLS].reverse();

export function Frameworks() {
  const containerRef = useRef(null);
  const { shouldAnimate } = useSectionActivity(containerRef, {
    rootMargin: "100px 0px",
  });

  return (
    <div
      ref={containerRef}
      className="relative flex h-[15rem] w-full flex-col items-center justify-center"
    >
      <OrbitingCircles iconSize={40} paused={!shouldAnimate}>
        {SKILLS.map((skill, index) => (
          <Icon key={index} src={`assets/logos/${skill}.svg`} />
        ))}
      </OrbitingCircles>
      <OrbitingCircles
        iconSize={25}
        radius={100}
        reverse
        speed={2}
        paused={!shouldAnimate}
      >
        {REVERSED_SKILLS.map((skill, index) => (
          <Icon key={index} src={`assets/logos/${skill}.svg`} />
        ))}
      </OrbitingCircles>
    </div>
  );
}

const Icon = ({ src }) => (
  <img src={src} className="duration-200 rounded-sm hover:scale-110" />
);
