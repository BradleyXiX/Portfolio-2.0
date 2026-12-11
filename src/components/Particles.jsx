import { twMerge } from "tailwind-merge";
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useSectionActivity } from "../utils/useSectionActivity";

function hexToRgb(hex) {
  hex = hex.replace("#", "");

  if (hex.length === 3) {
    hex = hex
      .split("")
      .map((char) => char + char)
      .join("");
  }

  const hexInt = parseInt(hex, 16);
  const red = (hexInt >> 16) & 255;
  const green = (hexInt >> 8) & 255;
  const blue = hexInt & 255;
  return [red, green, blue];
}

function remapValue(value, start1, end1, start2, end2) {
  const remapped =
    ((value - start1) * (end2 - start2)) / (end1 - start1) + start2;
  return remapped > 0 ? remapped : 0;
}

export const Particles = ({
  className = "",
  quantity = 100,
  staticity = 50,
  ease = 50,
  size = 0.4,
  refresh = false,
  color = "#ffffff",
  vx = 0,
  vy = 0,
  ...props
}) => {
  const canvasRef = useRef(null);
  const canvasContainerRef = useRef(null);
  const context = useRef(null);
  const circles = useRef([]);
  const mouse = useRef({ x: 0, y: 0 });
  const canvasSize = useRef({ w: 0, h: 0 });
  const cachedRect = useRef(null);
  const rafID = useRef(null);
  const resizeTimeout = useRef(null);
  const dpr = typeof window !== "undefined" ? window.devicePixelRatio || 1 : 1;

  const { isVisible, prefersReducedMotion, shouldAnimate } = useSectionActivity(
    canvasContainerRef,
    { rootMargin: "100px 0px" }
  );
  const [hasActivated, setHasActivated] = useState(false);

  useEffect(() => {
    if (hasActivated) return undefined;
    if (isVisible) {
      setHasActivated(true);
      return undefined;
    }
    const el = canvasContainerRef.current;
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

  const rgb = useMemo(() => hexToRgb(color), [color]);

  const updateCachedRect = useCallback(() => {
    if (canvasRef.current) {
      cachedRect.current = canvasRef.current.getBoundingClientRect();
    }
  }, []);

  const circleParams = useCallback(() => {
    const x = Math.floor(Math.random() * canvasSize.current.w);
    const y = Math.floor(Math.random() * canvasSize.current.h);
    const pSize = Math.floor(Math.random() * 2) + size;
    const targetAlpha = parseFloat((Math.random() * 0.6 + 0.1).toFixed(1));
    const dx = (Math.random() - 0.5) * 0.1;
    const dy = (Math.random() - 0.5) * 0.1;
    const magnetism = 0.1 + Math.random() * 4;
    return {
      x,
      y,
      translateX: 0,
      translateY: 0,
      size: pSize,
      alpha: 0,
      targetAlpha,
      dx,
      dy,
      magnetism,
    };
  }, [size]);

  const drawCircle = useCallback(
    (circle) => {
      if (!context.current) return;
      const { x, y, translateX, translateY, size: r, alpha } = circle;
      context.current.translate(translateX, translateY);
      context.current.beginPath();
      context.current.arc(x, y, r, 0, 2 * Math.PI);
      context.current.fillStyle = `rgba(${rgb.join(", ")}, ${alpha})`;
      context.current.fill();
      context.current.setTransform(dpr, 0, 0, dpr, 0, 0);
    },
    [dpr, rgb]
  );

  const clearContext = useCallback(() => {
    if (!context.current) return;
    context.current.clearRect(0, 0, canvasSize.current.w, canvasSize.current.h);
  }, []);

  const resizeCanvas = useCallback(() => {
    if (!canvasContainerRef.current || !canvasRef.current || !context.current) {
      return;
    }
    canvasSize.current.w = canvasContainerRef.current.offsetWidth;
    canvasSize.current.h = canvasContainerRef.current.offsetHeight;

    canvasRef.current.width = canvasSize.current.w * dpr;
    canvasRef.current.height = canvasSize.current.h * dpr;
    canvasRef.current.style.width = `${canvasSize.current.w}px`;
    canvasRef.current.style.height = `${canvasSize.current.h}px`;
    context.current.setTransform(dpr, 0, 0, dpr, 0, 0);
    updateCachedRect();
  }, [dpr, updateCachedRect]);

  const populateParticles = useCallback(
    (initialAlphaVisible = false) => {
      clearContext();
      const nextCircles = [];
      for (let i = 0; i < quantity; i++) {
        const circle = circleParams();
        if (initialAlphaVisible) {
          circle.alpha = circle.targetAlpha;
        }
        nextCircles.push(circle);
        drawCircle(circle);
      }
      circles.current = nextCircles;
    },
    [circleParams, clearContext, drawCircle, quantity]
  );

  const initCanvas = useCallback(() => {
    resizeCanvas();
    populateParticles(prefersReducedMotion);
  }, [populateParticles, prefersReducedMotion, resizeCanvas]);

  // Initialize canvas and handle debounced viewport resize
  useEffect(() => {
    if (!hasActivated) return undefined;
    if (canvasRef.current) {
      context.current = canvasRef.current.getContext("2d");
    }
    initCanvas();

    const handleResize = () => {
      if (resizeTimeout.current) {
        clearTimeout(resizeTimeout.current);
      }
      resizeTimeout.current = setTimeout(() => {
        initCanvas();
      }, 200);
    };

    window.addEventListener("resize", handleResize);
    return () => {
      if (resizeTimeout.current) {
        clearTimeout(resizeTimeout.current);
      }
      window.removeEventListener("resize", handleResize);
    };
  }, [hasActivated, initCanvas, refresh]);

  // Ref-based pointer tracking with cached bounds (zero React setState on mousemove)
  useEffect(() => {
    if (!shouldAnimate) return undefined;

    updateCachedRect();

    const handleMouseMove = (event) => {
      const rect = cachedRect.current;
      if (!rect) return;
      const { w, h } = canvasSize.current;
      const x = event.clientX - rect.left - w / 2;
      const y = event.clientY - rect.top - h / 2;
      if (x < w / 2 && x > -w / 2 && y < h / 2 && y > -h / 2) {
        mouse.current.x = x;
        mouse.current.y = y;
      }
    };

    window.addEventListener("mousemove", handleMouseMove, { passive: true });
    window.addEventListener("scroll", updateCachedRect, { passive: true });

    return () => {
      window.removeEventListener("mousemove", handleMouseMove);
      window.removeEventListener("scroll", updateCachedRect);
    };
  }, [shouldAnimate, updateCachedRect]);

  // Gate RAF animation loop by section visibility, tab visibility, and reduced motion
  useEffect(() => {
    if (!shouldAnimate) {
      if (rafID.current != null) {
        window.cancelAnimationFrame(rafID.current);
        rafID.current = null;
      }
      if (isVisible && prefersReducedMotion && circles.current.length > 0) {
        clearContext();
        for (let i = 0; i < circles.current.length; i++) {
          const c = circles.current[i];
          c.alpha = c.targetAlpha;
          drawCircle(c);
        }
      }
      return undefined;
    }

    let cancelled = false;

    const animate = () => {
      if (cancelled) return;
      clearContext();
      const list = circles.current;
      const { w, h } = canvasSize.current;

      for (let i = 0; i < list.length; i++) {
        const circle = list[i];
        const edge = [
          circle.x + circle.translateX - circle.size,
          w - circle.x - circle.translateX - circle.size,
          circle.y + circle.translateY - circle.size,
          h - circle.y - circle.translateY - circle.size,
        ];
        const closestEdge = Math.min(edge[0], edge[1], edge[2], edge[3]);
        const remapClosestEdge = parseFloat(
          remapValue(closestEdge, 0, 20, 0, 1).toFixed(2)
        );
        if (remapClosestEdge > 1) {
          circle.alpha += 0.02;
          if (circle.alpha > circle.targetAlpha) {
            circle.alpha = circle.targetAlpha;
          }
        } else {
          circle.alpha = circle.targetAlpha * remapClosestEdge;
        }
        circle.x += circle.dx + vx;
        circle.y += circle.dy + vy;
        circle.translateX +=
          (mouse.current.x / (staticity / circle.magnetism) -
            circle.translateX) /
          ease;
        circle.translateY +=
          (mouse.current.y / (staticity / circle.magnetism) -
            circle.translateY) /
          ease;

        drawCircle(circle);

        // Replace out-of-bounds circle in-place to keep array length strictly bounded
        if (
          circle.x < -circle.size ||
          circle.x > w + circle.size ||
          circle.y < -circle.size ||
          circle.y > h + circle.size
        ) {
          list[i] = circleParams();
        }
      }

      rafID.current = window.requestAnimationFrame(animate);
    };

    if (rafID.current != null) {
      window.cancelAnimationFrame(rafID.current);
    }
    rafID.current = window.requestAnimationFrame(animate);

    return () => {
      cancelled = true;
      if (rafID.current != null) {
        window.cancelAnimationFrame(rafID.current);
        rafID.current = null;
      }
    };
  }, [
    circleParams,
    clearContext,
    drawCircle,
    ease,
    isVisible,
    prefersReducedMotion,
    shouldAnimate,
    staticity,
    vx,
    vy,
  ]);

  return (
    <div
      className={twMerge("pointer-events-none", className)}
      ref={canvasContainerRef}
      aria-hidden="true"
      {...props}
    >
      <canvas ref={canvasRef} className="size-full" />
    </div>
  );
};
