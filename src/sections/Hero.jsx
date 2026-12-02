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

function shouldWithholdAuto3D() {
  if (typeof navigator === "undefined") return false;
  const conn = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
  if (!conn) return false;
  if (conn.saveData === true) return true;
  // Connection estimates can start at 2g on a fresh visit. They must not
  // permanently hold the scene until a visitor presses Load 3D.
  return false;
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
        fetchPriority="high"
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
  const [userRequested3D, setUserRequested3D] = useState(false);
  const [sceneStatus, setSceneStatus] = useState(() => {
    if (isDirectNonHeroHash()) return "idle";
    return shouldWithholdAuto3D() ? "deferred" : "loading";
  });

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

  // Schedule HeroScene after essential first paint commits, respecting Save-Data
  // unless explicitly requested by the user, and guarded against unmount/late resolves.
  useEffect(() => {
    if (!shouldMountScene || HeroSceneComponent || sceneStatus === "error") {
      return undefined;
    }

    if (shouldWithholdAuto3D() && !userRequested3D) {
      setSceneStatus("deferred");
      return undefined;
    }

    if (!isWebGLSupported()) {
      generationRef.current += 1;
      setSceneStatus("error");
      return undefined;
    }

    const activeGen = ++generationRef.current;
    setSceneStatus("loading");

    let raf2 = null;
    const raf1 = window.requestAnimationFrame(() => {
      raf2 = window.requestAnimationFrame(() => {
        if (generationRef.current !== activeGen) return;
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
      });
    });

    return () => {
      window.cancelAnimationFrame(raf1);
      if (raf2 != null) window.cancelAnimationFrame(raf2);
    };
  }, [HeroSceneComponent, sceneStatus, shouldMountScene, userRequested3D]);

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
      className="relative flex items-start justify-center md:items-start md:justify-start min-h-screen c-space"
    >
      <HeroText />
      <ParallaxBackground shouldLoadMedia={shouldMountScene} />
      <figure
        className="absolute inset-0 z-0"
        style={{ width: "100vw", height: "100%", left: "calc(50% - 50vw)" }}
      >
        {shouldMountScene && HeroSceneComponent && sceneStatus !== "error" ? (
          <div
            data-hero-scene-stage="true"
            className={
              isSceneReady
                ? "hero-live-stage w-full h-full opacity-100"
                : "hero-live-stage w-full h-full opacity-0 pointer-events-none"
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

        {shouldMountScene ? (
          <div
            className={`hero-still-stage absolute inset-0 w-full h-full pointer-events-none ${isSceneReady ? "opacity-0" : "opacity-100"}`}
            aria-hidden="true"
            data-hero-fallback={
              sceneStatus === "error"
                ? "error"
                : sceneStatus === "deferred"
                  ? "deferred"
                  : "loading"
            }
          >
            <HeroSceneStill
              label={
                sceneStatus === "error" || sceneStatus === "deferred"
                  ? "3D astronaut scene fallback preview"
                  : ""
              }
            />
          </div>
        ) : null}

        {sceneStatus === "deferred" ? (
          <button
            type="button"
            data-hero-load-3d="true"
            onClick={() => setUserRequested3D(true)}
            className="absolute bottom-6 right-6 z-20 rounded-full border border-white/20 bg-primary/80 px-4 py-2 text-xs font-medium text-neutral-200 backdrop-blur-md transition hover:border-white/40 hover:text-white cursor-pointer"
          >
            Load 3D scene
          </button>
        ) : null}
      </figure>
    </section>
  );
};

export default Hero;
