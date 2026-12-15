import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { useMediaQuery } from "react-responsive";
import HeroText from "../components/HeroText";
import ParallaxBackground from "../components/ParallaxBackground";
import CanvasErrorBoundary from "../components/CanvasErrorBoundary";
import { useSectionActivity } from "../utils/useSectionActivity";

const HERO_MODEL_URL = "/models/tenhun_falling_spaceman_fanart.glb";
const HeroScene = lazy(() => import("../components/HeroScene"));

function isDirectNonHeroHash() {
  if (typeof window === "undefined") return false;
  const hash = window.location.hash;
  return hash === "#About" || hash === "#Projects" || hash === "#Contact";
}

const Hero = () => {
  const heroRef = useRef(null);
  const isMobile = useMediaQuery({ maxWidth: 853 });
  const { isVisible, shouldAnimate } = useSectionActivity(heroRef, {
    rootMargin: "100px 0px",
  });
  const [shouldMountScene, setShouldMountScene] = useState(
    () => !isDirectNonHeroHash()
  );

  useEffect(() => {
    if (!shouldMountScene && isVisible) {
      setShouldMountScene(true);
    }
  }, [isVisible, shouldMountScene]);

  useEffect(() => {
    if (!shouldMountScene || typeof document === "undefined" || !document.head) {
      return undefined;
    }
    const existing = document.head.querySelector('link[data-hero-glb="true"]');
    if (!existing) {
      const link = document.createElement("link");
      link.rel = "preload";
      link.as = "fetch";
      link.href = HERO_MODEL_URL;
      link.crossOrigin = "anonymous";
      link.dataset.heroGlb = "true";
      document.head.appendChild(link);
    }
    return undefined;
  }, [shouldMountScene]);

  return (
    <section
      id="Home"
      ref={heroRef}
      className="flex items-start justify-center md:items-start md:justify-start min-h-screen overflow-hidden c-space"
    >
      <HeroText />
      <ParallaxBackground />
      <figure
        className="absolute inset-0"
        style={{ width: "100vw", height: "100vh" }}
      >
        {shouldMountScene ? (
          <CanvasErrorBoundary>
            <Suspense fallback={null}>
              <HeroScene
                isMobile={isMobile}
                isVisible={isVisible}
                shouldAnimate={shouldAnimate}
              />
            </Suspense>
          </CanvasErrorBoundary>
        ) : null}
      </figure>
    </section>
  );
};

export default Hero;
