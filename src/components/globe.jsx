"use client";

import createGlobe from "cobe";
import { useMotionValue, useSpring } from "motion/react";
import { useCallback, useEffect, useRef, useState } from "react";
import { twMerge } from "tailwind-merge";
import { useSectionActivity } from "../utils/useSectionActivity";

const MOVEMENT_DAMPING = 1400;
const REDUCED_DRAG_DAMPING = 220;

const GLOBE_CONFIG = {
  width: 800,
  height: 800,
  onRender: () => {},
  devicePixelRatio: 2,
  phi: 0,
  theta: 0.3,
  dark: 1,
  diffuse: 0.4,
  mapSamples: 16000,
  mapBrightness: 1.2,
  baseColor: [1, 1, 1],
  markerColor: [1, 1, 1],
  glowColor: [1, 1, 1],
  markers: [
    { location: [14.5995, 120.9842], size: 0.03 },
    { location: [19.076, 72.8777], size: 0.1 },
    { location: [23.8103, 90.4125], size: 0.05 },
    { location: [30.0444, 31.2357], size: 0.07 },
    { location: [39.9042, 116.4074], size: 0.08 },
    { location: [-23.5505, -46.6333], size: 0.1 },
    { location: [19.4326, -99.1332], size: 0.1 },
    { location: [40.7128, -74.006], size: 0.1 },
    { location: [34.6937, 135.5022], size: 0.05 },
    { location: [41.0082, 28.9784], size: 0.06 },
  ],
};

export function Globe({ className, canvasClassName, config = GLOBE_CONFIG }) {
  const containerRef = useRef(null);
  const canvasRef = useRef(null);
  const globeRef = useRef(null);
  const phiRef = useRef(0);
  const widthRef = useRef(0);
  const pendingFrameRef = useRef(null);
  const pointerInteracting = useRef(null);
  const pointerInteractionMovement = useRef(0);

  const { isVisible, prefersReducedMotion, shouldAnimate } = useSectionActivity(
    containerRef,
    { rootMargin: "100px 0px" }
  );
  const [hasActivated, setHasActivated] = useState(false);
  const isVisibleRef = useRef(isVisible);
  const prefersReducedMotionRef = useRef(prefersReducedMotion);
  const shouldAnimateRef = useRef(shouldAnimate);
  isVisibleRef.current = isVisible;
  prefersReducedMotionRef.current = prefersReducedMotion;
  shouldAnimateRef.current = shouldAnimate;

  useEffect(() => {
    if (hasActivated) return undefined;
    if (isVisible) {
      setHasActivated(true);
      return undefined;
    }
    const el = containerRef.current;
    if (!el) return undefined;
    if (typeof IntersectionObserver === "undefined") {
      setHasActivated(true);
      return undefined;
    }
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setHasActivated(true);
          observer.disconnect();
        }
      },
      { root: null, rootMargin: "350px 0px", threshold: 0 }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [hasActivated, isVisible]);

  const r = useMotionValue(0);
  const rs = useSpring(r, {
    mass: 1,
    damping: 30,
    stiffness: 100,
  });

  const cancelPendingFrame = useCallback(() => {
    if (pendingFrameRef.current != null) {
      window.cancelAnimationFrame(pendingFrameRef.current);
      pendingFrameRef.current = null;
    }
  }, []);

  /**
   * Coalesced one-shot render using phenomenon's supported render() method
   * when the continuous loop is paused (shouldRender === false). Never draws
   * while offscreen or hidden.
   */
  const requestSingleFrame = useCallback(() => {
    if (!globeRef.current || !isVisibleRef.current || shouldAnimateRef.current) {
      return;
    }
    if (pendingFrameRef.current != null) return;
    pendingFrameRef.current = window.requestAnimationFrame(() => {
      pendingFrameRef.current = null;
      if (
        globeRef.current &&
        isVisibleRef.current &&
        !shouldAnimateRef.current &&
        typeof globeRef.current.render === "function"
      ) {
        globeRef.current.render();
      }
    });
  }, []);

  const updatePointerInteraction = (value) => {
    pointerInteracting.current = value;
    if (canvasRef.current) {
      canvasRef.current.style.cursor = value !== null ? "grabbing" : "grab";
    }
  };

  const updateMovement = (clientX) => {
    if (pointerInteracting.current !== null) {
      const delta = clientX - pointerInteracting.current;
      pointerInteractionMovement.current = delta;
      if (prefersReducedMotionRef.current) {
        // Direct manipulation in reduced motion: immediate angle update + one-shot redraw, no spring tail
        pointerInteracting.current = clientX;
        const next = r.get() + delta / REDUCED_DRAG_DAMPING;
        r.jump(next);
        rs.jump(next);
        requestSingleFrame();
      } else {
        r.set(r.get() + delta / MOVEMENT_DAMPING);
      }
    }
  };

  useEffect(() => {
    if (!hasActivated) return undefined;
    const canvas = canvasRef.current;
    if (!canvas) return undefined;

    const onResize = () => {
      if (canvasRef.current) {
        const nextWidth = canvasRef.current.offsetWidth;
        if (nextWidth > 0 && nextWidth !== widthRef.current) {
          widthRef.current = nextWidth;
          if (isVisibleRef.current && !shouldAnimateRef.current) {
            requestSingleFrame();
          }
        }
      }
    };

    window.addEventListener("resize", onResize);
    let resizeObserver = null;
    if (typeof ResizeObserver !== "undefined" && containerRef.current) {
      resizeObserver = new ResizeObserver(onResize);
      resizeObserver.observe(containerRef.current);
    }
    onResize();

    // Deterministic texture-readiness hook: cobe uploads its inline map PNG
    // asynchronously via Image.onload -> gl.texImage2D(..., HTMLImageElement).
    // Wrapping texImage2D on this canvas context triggers one redraw the exact
    // moment the real map image uploads (regardless of delay), then unwraps.
    const gl =
      canvas.getContext("webgl2") ||
      canvas.getContext("webgl") ||
      canvas.getContext("experimental-webgl");
    const origTexImage2D = gl ? gl.texImage2D : null;
    let restoredTexHook = false;

    const restoreTexHook = () => {
      if (gl && origTexImage2D && !restoredTexHook) {
        gl.texImage2D = origTexImage2D;
        restoredTexHook = true;
      }
    };

    if (gl && origTexImage2D) {
      gl.texImage2D = function wrappedTexImage2D(...args) {
        const res = origTexImage2D.apply(this, args);
        const sourceArg = args[args.length - 1];
        if (
          typeof HTMLImageElement !== "undefined" &&
          sourceArg instanceof HTMLImageElement
        ) {
          restoreTexHook();
          if (isVisibleRef.current && !shouldAnimateRef.current) {
            requestSingleFrame();
          }
        }
        return res;
      };
    }

    const globe = createGlobe(canvas, {
      ...config,
      width: widthRef.current * 2,
      height: widthRef.current * 2,
      onRender: (state) => {
        if (!pointerInteracting.current && shouldAnimateRef.current) {
          phiRef.current += 0.005;
        }
        state.phi = phiRef.current + rs.get();
        state.width = widthRef.current * 2;
        state.height = widthRef.current * 2;
      },
    });
    globeRef.current = globe;

    if (!shouldAnimateRef.current && typeof globe.toggle === "function") {
      globe.toggle(false);
    }

    const fadeTimer = setTimeout(() => {
      if (canvasRef.current) {
        canvasRef.current.style.opacity = "1";
      }
    }, 0);

    return () => {
      clearTimeout(fadeTimer);
      restoreTexHook();
      cancelPendingFrame();
      globe.destroy();
      globeRef.current = null;
      if (resizeObserver) resizeObserver.disconnect();
      window.removeEventListener("resize", onResize);
    };
  }, [cancelPendingFrame, config, hasActivated, requestSingleFrame, rs]);

  // Pause/resume cobe's underlying phenomenon RAF + WebGL loop
  useEffect(() => {
    const globe = globeRef.current;
    if (!globe || typeof globe.toggle !== "function") return undefined;

    if (shouldAnimate) {
      cancelPendingFrame();
      globe.toggle(true);
      return undefined;
    }

    globe.toggle(false);

    if (isVisible && prefersReducedMotion) {
      requestSingleFrame();
      return () => {
        cancelPendingFrame();
      };
    }

    cancelPendingFrame();
    return undefined;
  }, [cancelPendingFrame, isVisible, prefersReducedMotion, requestSingleFrame, shouldAnimate]);

  return (
    <div
      ref={containerRef}
      className={twMerge(
        "mx-auto aspect-[1/1] w-full max-w-[600px]",
        className
      )}
    >
      <canvas
        className={twMerge(
          "size-[30rem] opacity-0 transition-opacity duration-500 [contain:layout_paint_size]",
          canvasClassName
        )}
        ref={canvasRef}
        onPointerDown={(e) => {
          pointerInteracting.current = e.clientX;
          updatePointerInteraction(e.clientX);
        }}
        onPointerUp={() => updatePointerInteraction(null)}
        onPointerOut={() => updatePointerInteraction(null)}
        onMouseMove={(e) => updateMovement(e.clientX)}
        onTouchMove={(e) =>
          e.touches[0] && updateMovement(e.touches[0].clientX)
        }
      />
    </div>
  );
}
