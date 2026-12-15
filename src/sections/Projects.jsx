import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { myProjects } from "../constants";
import { ProjectCaseStudyTheater } from "../components/ProjectCaseStudyTheater";
import { useSectionActivity } from "../utils/useSectionActivity";
import "./projects-gallery.css";

const PREWARM_MARGIN_PX = 200;

const Projects = () => {
  const sectionRef = useRef(null);
  const warmedRef = useRef(false);
  const mountedRef = useRef(true);
  const [activeProjectId, setActiveProjectId] = useState(
    myProjects && myProjects.length > 0 ? myProjects[0].id : null
  );
  const [renderWarmState, setRenderWarmState] = useState("idle");

  const { shouldAnimate } = useSectionActivity(sectionRef, {
    rootMargin: "200px 0px",
  });

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  // Honor direct /#Projects fragment loads after SPA mount using CSS scroll-margin-top
  useLayoutEffect(() => {
    if (
      typeof window !== "undefined" &&
      window.location.hash === "#Projects" &&
      sectionRef.current
    ) {
      sectionRef.current.scrollIntoView({ behavior: "instant", block: "start" });
    }
  }, []);

  // Passively wake Render-hosted demo only after confirmed proximity to #Projects
  useEffect(() => {
    if (warmedRef.current) return undefined;
    const element = sectionRef.current;
    if (!element) return undefined;

    const coldTarget = myProjects.find(
      (project) =>
        project.deployment?.mode === "cold-wake" && project.deployment?.warmUrl
    );
    if (!coldTarget) return undefined;

    let observer = null;
    let inProximity = false;

    const cleanup = () => {
      if (observer) {
        observer.disconnect();
        observer = null;
      }
      if (typeof document !== "undefined") {
        document.removeEventListener("visibilitychange", onVisibilityChange);
      }
    };

    const triggerWarmup = () => {
      if (warmedRef.current) return false;
      if (
        typeof document !== "undefined" &&
        document.visibilityState === "hidden"
      ) {
        return false;
      }

      warmedRef.current = true;
      setRenderWarmState("warming");
      cleanup();

      fetch(coldTarget.deployment.warmUrl, {
        method: "GET",
        mode: "no-cors",
        cache: "no-store",
      })
        .then(() => {
          if (mountedRef.current) {
            setRenderWarmState("attempted");
          }
        })
        .catch(() => {
          if (mountedRef.current) {
            setRenderWarmState("idle");
          }
        });

      return true;
    };

    const onVisibilityChange = () => {
      if (inProximity) {
        triggerWarmup();
      }
    };

    const rect = element.getBoundingClientRect();
    const vh = typeof window !== "undefined" ? window.innerHeight || 0 : 0;
    const isDisplayed = rect.width > 0 || rect.height > 0;
    inProximity =
      isDisplayed &&
      rect.bottom > -PREWARM_MARGIN_PX &&
      rect.top < vh + PREWARM_MARGIN_PX;

    if (inProximity && triggerWarmup()) {
      return undefined;
    }

    if (typeof document !== "undefined") {
      document.addEventListener("visibilitychange", onVisibilityChange);
    }

    if (typeof IntersectionObserver !== "undefined") {
      observer = new IntersectionObserver(
        (entries) => {
          const entry = entries[entries.length - 1];
          if (!entry) return;
          inProximity = entry.isIntersecting;
          if (inProximity) {
            triggerWarmup();
          }
        },
        { root: null, rootMargin: `${PREWARM_MARGIN_PX}px 0px`, threshold: 0 }
      );
      observer.observe(element);
    }

    return cleanup;
  }, []);

  return (
    <section
      id="Projects"
      ref={sectionRef}
      aria-labelledby="projects-heading"
      className="projects-theater-section c-space section-spacing"
    >
      <header className="projects-intro-row">
        <div className="projects-intro-lead">
          <div className="projects-eyebrow-row">
            <p className="projects-kicker">Selected Work / 01–05</p>
            <span className="projects-eyebrow-rule" aria-hidden="true" />
          </div>
          <h2 id="projects-heading" className="projects-heading">
            Featured Engineering Projects
          </h2>
        </div>
        <p className="projects-intro-summary">
          Production web applications, retrieval consoles, and data workflows.
          Inspect each build as a live interface or an interactive system schematic.
        </p>
      </header>

      <ProjectCaseStudyTheater
        projects={myProjects}
        activeProjectId={activeProjectId}
        onSelectProject={setActiveProjectId}
        renderWarmState={renderWarmState}
        shouldAnimate={shouldAnimate}
      />
    </section>
  );
};

export default Projects;
