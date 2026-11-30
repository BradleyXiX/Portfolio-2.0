import { useEffect, useState } from "react";

const REDUCED_MOTION_QUERY = "(prefers-reduced-motion: reduce)";

function getInitialDocumentVisible() {
  if (typeof document === "undefined") return true;
  return document.visibilityState !== "hidden";
}

function getInitialReducedMotion() {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
    return false;
  }
  return window.matchMedia(REDUCED_MOTION_QUERY).matches;
}

function parseVerticalRootMarginPx(rootMargin) {
  if (typeof rootMargin !== "string") return { top: 0, bottom: 0 };
  const parts = rootMargin.trim().split(/\s+/);
  const toPx = (token) => {
    const match = /^(-?\d+(?:\.\d+)?)px$/i.exec(token || "");
    return match ? Number(match[1]) : 0;
  };
  if (parts.length === 1) {
    const v = toPx(parts[0]);
    return { top: v, bottom: v };
  }
  if (parts.length === 2) {
    const v = toPx(parts[0]);
    return { top: v, bottom: v };
  }
  return { top: toPx(parts[0]), bottom: toPx(parts[2]) };
}

/**
 * Tracks whether a section element intersects the viewport, whether the
 * document tab is visible, and whether the user prefers reduced motion.
 * Uses IntersectionObserver, visibilitychange, and matchMedia listeners
 * with full StrictMode-safe cleanup (no scroll listeners or polling loops).
 */
export function useSectionActivity(targetRef, options = {}) {
  const { rootMargin = "150px 0px", threshold = 0 } = options;

  const [isIntersecting, setIsIntersecting] = useState(true);
  const [isDocumentVisible, setIsDocumentVisible] = useState(getInitialDocumentVisible);
  const [prefersReducedMotion, setPrefersReducedMotion] = useState(getInitialReducedMotion);

  useEffect(() => {
    const element = targetRef?.current;
    if (!element) return undefined;

    if (typeof IntersectionObserver === "undefined") {
      // Conservative fallback when IntersectionObserver is unavailable
      setIsIntersecting(true);
      return undefined;
    }

    // Align initial synchronous viewport check with the configured rootMargin
    const rect = element.getBoundingClientRect();
    const { top: topMargin, bottom: bottomMargin } = parseVerticalRootMarginPx(rootMargin);
    const vh = window.innerHeight || 0;
    const isDisplayed = rect.width > 0 || rect.height > 0;
    const initiallyInView =
      isDisplayed && rect.bottom > -topMargin && rect.top < vh + bottomMargin;
    setIsIntersecting(initiallyInView);

    const observer = new IntersectionObserver(
      (entries) => {
        const entry = entries[entries.length - 1];
        if (entry) {
          setIsIntersecting(entry.isIntersecting);
        }
      },
      { root: null, rootMargin, threshold }
    );

    observer.observe(element);
    return () => {
      observer.disconnect();
    };
  }, [targetRef, rootMargin, threshold]);

  useEffect(() => {
    if (typeof document === "undefined") return undefined;

    const handleVisibilityChange = () => {
      setIsDocumentVisible(document.visibilityState !== "hidden");
    };

    handleVisibilityChange();
    document.addEventListener("visibilitychange", handleVisibilityChange);
    return () => {
      document.removeEventListener("visibilitychange", handleVisibilityChange);
    };
  }, []);

  useEffect(() => {
    if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
      return undefined;
    }

    const mediaQuery = window.matchMedia(REDUCED_MOTION_QUERY);
    const handleChange = (event) => {
      setPrefersReducedMotion(event.matches);
    };

    setPrefersReducedMotion(mediaQuery.matches);
    mediaQuery.addEventListener("change", handleChange);
    return () => {
      mediaQuery.removeEventListener("change", handleChange);
    };
  }, []);

  const isVisible = isIntersecting && isDocumentVisible;
  const shouldAnimate = isVisible && !prefersReducedMotion;

  return { isVisible, prefersReducedMotion, shouldAnimate };
}
