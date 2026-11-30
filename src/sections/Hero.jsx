import { Component, useCallback, useEffect, useRef, useState } from "react";
import { useMediaQuery } from "react-responsive";
import HeroText from "../components/HeroText";
import ParallaxBackground from "../components/ParallaxBackground";
import { useSectionActivity } from "../utils/useSectionActivity";

const ENHANCEMENT_TIMEOUT_MS = 20000;

function isDirectNonHeroHash() {
  if (typeof window === "undefined") return false;
  const hash = window.location.hash;
  return Boolean(hash && hash !== "#Home");
}

function isWebGLSupported() {
  if (typeof document === "undefined") return false;
  try {
    const canvas = document.createElement("canvas");
    const gl =
      canvas.getContext("webgl2") ||
      canvas.getContext("webgl") ||
      canvas.getContext("experimental-webgl");
    if (!gl) return false;
    const loseCtx = gl.getExtension?.("WEBGL_lose_context");
    loseCtx?.loseContext?.();
    return true;
  } catch {
    return false;
  }
}

function HeroSceneStill({ label }) {
  return (
    <picture className="block w-full h-full pointer-events-none select-none">
      <source
        media="(max-width: 853px)"
        srcSet="/assets/optimized/hero-astronaut-still-mobile.webp"
        type="image/webp"
      />
      <img
        src="/assets/optimized/hero-astronaut-still.webp"
        alt={label}
        width={1440}
        height={1000}
        decoding="async"
        className="w-full h-full object-cover object-center pointer-events-none select-none"
      />
    </picture>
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

  componentDidCatch() {
    if (typeof this.props.onError === "function") {
      this.props.onError("scene-render-error");
    }
  }

  render() {
    if (this.state.hasError) {
      return null;
    }
    return this.props.children;
  }
}

const Hero = () => {
  const heroRef = useRef(null);
  const generationRef = useRef(0);
  const isMobile = useMediaQuery({ maxWidth: 853 });
  const { isVisible, prefersReducedMotion, shouldAnimate } = useSectionActivity(
    heroRef,
    { rootMargin: "0px" }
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
  const [HeroSceneComponent, setHeroSceneComponent] = useState(null);
  const [sceneStatus, setSceneStatus] = useState(() =>
    !isDirectNonHeroHash() ? "loading" : "idle"
  );

  useEffect(() => {
    return () => {
      generationRef.current += 1;
    };
  }, []);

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

  // Load HeroScene once when enhancement is requested, guarded against
  // unsupported WebGL, unmount, and late-resolving imports.
  useEffect(() => {
    if (!shouldMountScene || HeroSceneComponent || sceneStatus === "error") {
      return undefined;
    }

    if (!isWebGLSupported()) {
      generationRef.current += 1;
      setSceneStatus("error");
      return undefined;
    }

    const activeGen = ++generationRef.current;
    setSceneStatus("loading");

    import("../components/HeroScene")
      .then((mod) => {
        if (generationRef.current !== activeGen) return;
        setHeroSceneComponent(() => mod.default);
      })
      .catch(() => {
        if (generationRef.current !== activeGen) return;
        setHeroSceneComponent(null);
        setSceneStatus("error");
      });

    return undefined;
  }, [HeroSceneComponent, sceneStatus, shouldMountScene]);

  // Bounded timeout while visible and loading: stop stalled enhancement and
  // keep the clean artwork-only poster rather than revealing an empty canvas.
  useEffect(() => {
    if (sceneStatus !== "loading" || !isVisible) return undefined;
    const activeGen = generationRef.current;
    const timer = window.setTimeout(() => {
      if (generationRef.current !== activeGen) return;
      generationRef.current += 1;
      setHeroSceneComponent(null);
      setSceneStatus("error");
    }, ENHANCEMENT_TIMEOUT_MS);

    return () => {
      window.clearTimeout(timer);
    };
  }, [isVisible, sceneStatus]);

  const handleSceneReady = useCallback(() => {
    setSceneStatus((prev) => (prev === "loading" ? "ready" : prev));
  }, []);

  const handleSceneError = useCallback(() => {
    generationRef.current += 1;
    setHeroSceneComponent(null);
    setSceneStatus("error");
  }, []);

  const isSceneReady = sceneStatus === "ready" && Boolean(HeroSceneComponent);

  return (
    <section
      id="Home"
      ref={heroRef}
      data-hero-scene-state={sceneStatus}
      className="flex items-start justify-center md:items-start md:justify-start min-h-screen overflow-hidden c-space"
    >
      <HeroText />
      <ParallaxBackground />
      <figure
        className="absolute inset-0 z-0"
        style={{ width: "100vw", height: "100vh" }}
      >
        {shouldMountScene && HeroSceneComponent && sceneStatus !== "error" ? (
          <div
            data-hero-scene-stage="true"
            className={
              isSceneReady
                ? "w-full h-full opacity-100"
                : "w-full h-full opacity-0 pointer-events-none"
            }
          >
            <HeroCanvasErrorBoundary onError={handleSceneError}>
              <HeroSceneComponent
                isMobile={isMobile}
                isVisible={isVisible}
                prefersReducedMotion={prefersReducedMotion}
                shouldAnimate={shouldAnimate}
                onSceneReady={handleSceneReady}
                onSceneError={handleSceneError}
              />
            </HeroCanvasErrorBoundary>
          </div>
        ) : null}

        {shouldMountScene && !isSceneReady ? (
          <div
            className="absolute inset-0 w-full h-full pointer-events-none"
            data-hero-fallback={sceneStatus === "error" ? "error" : "loading"}
          >
            <HeroSceneStill
              label={
                sceneStatus === "error"
                  ? "3D astronaut scene fallback preview"
                  : ""
              }
            />
          </div>
        ) : null}
      </figure>
    </section>
  );
};

export default Hero;
