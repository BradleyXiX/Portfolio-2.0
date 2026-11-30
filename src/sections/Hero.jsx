import { Component, Suspense, lazy, useEffect, useRef, useState } from "react";
import { useMediaQuery } from "react-responsive";
import HeroText from "../components/HeroText";
import ParallaxBackground from "../components/ParallaxBackground";
import { useSectionActivity } from "../utils/useSectionActivity";

const HeroScene = lazy(() => import("../components/HeroScene"));

function isDirectNonHeroHash() {
  if (typeof window === "undefined") return false;
  const hash = window.location.hash;
  return Boolean(hash && hash !== "#Home");
}

function HeroSceneStill({ label }) {
  return (
    <img
      src="/assets/optimized/hero-astronaut-still.webp"
      alt={label}
      width={1440}
      height={1000}
      decoding="async"
      className="w-full h-full object-cover object-center pointer-events-none select-none"
    />
  );
}

class HeroCanvasErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div
          className="w-full h-full pointer-events-none"
          data-hero-fallback="error"
        >
          <HeroSceneStill label="3D astronaut scene fallback preview" />
        </div>
      );
    }
    return this.props.children;
  }
}

const Hero = () => {
  const heroRef = useRef(null);
  const isMobile = useMediaQuery({ maxWidth: 853 });
  const { isVisible, prefersReducedMotion, shouldAnimate } = useSectionActivity(
    heroRef,
    { rootMargin: "150px 0px" }
  );

  // Request the lazy 3D scene immediately on normal root/#Home entry,
  // but defer it on direct #Projects/#About/#Contact entry until after
  // initial hash scroll settles and #Home actually nears the viewport.
  const [shouldMountScene, setShouldMountScene] = useState(
    () => !isDirectNonHeroHash()
  );
  const [readyToObserveHashEntry, setReadyToObserveHashEntry] = useState(
    () => !isDirectNonHeroHash()
  );

  useEffect(() => {
    if (readyToObserveHashEntry) return undefined;
    let raf2 = null;
    const raf1 = window.requestAnimationFrame(() => {
      raf2 = window.requestAnimationFrame(() => {
        setReadyToObserveHashEntry(true);
      });
    });
    return () => {
      window.cancelAnimationFrame(raf1);
      if (raf2 != null) window.cancelAnimationFrame(raf2);
    };
  }, [readyToObserveHashEntry]);

  useEffect(() => {
    if (readyToObserveHashEntry && !shouldMountScene && isVisible) {
      setShouldMountScene(true);
    }
  }, [isVisible, readyToObserveHashEntry, shouldMountScene]);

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
          <HeroCanvasErrorBoundary>
            <Suspense
              fallback={
                <div
                  className="w-full h-full pointer-events-none"
                  data-hero-fallback="loading"
                >
                  <HeroSceneStill label="" />
                </div>
              }
            >
              <HeroScene
                isMobile={isMobile}
                isVisible={isVisible}
                prefersReducedMotion={prefersReducedMotion}
                shouldAnimate={shouldAnimate}
              />
            </Suspense>
          </HeroCanvasErrorBoundary>
        ) : null}
      </figure>
    </section>
  );
};

export default Hero;
