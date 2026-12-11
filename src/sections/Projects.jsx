import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { myProjects } from "../constants";
import { ProjectCaseStudyTheater } from "../components/ProjectCaseStudyTheater";
import { useSectionActivity } from "../utils/useSectionActivity";
import "./projects-gallery.css";

const Projects = () => {
  const sectionRef = useRef(null);
  const warmedRef = useRef(false);
  const mountedRef = useRef(true);
  const [activeProjectId, setActiveProjectId] = useState(
    myProjects && myProjects.length > 0 ? myProjects[0].id : null
  );
  const [renderWarmState, setRenderWarmState] = useState("idle");

  const { isVisible, shouldAnimate } = useSectionActivity(sectionRef, {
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

  // Passively wake Render-hosted demo once #Projects approaches the viewport
  useEffect(() => {
    if (!isVisible || warmedRef.current) return undefined;
    const coldTarget = myProjects.find(
      (project) => project.deployment?.mode === "cold-wake" && project.deployment?.warmUrl
    );
    if (!coldTarget) return undefined;

    warmedRef.current = true;
    setRenderWarmState("warming");

    fetch(coldTarget.deployment.warmUrl, {
      method: "GET",
      mode: "no-cors",
      cache: "no-store",
    })
      .then(() => {
        if (mountedRef.current) {
          setRenderWarmState("ready");
        }
      })
      .catch(() => {
        if (mountedRef.current) {
          setRenderWarmState("idle");
        }
      });

    return undefined;
  }, [isVisible]);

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
