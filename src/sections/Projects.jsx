import React, { useState, useEffect } from "react";
import { myProjects } from "../constants";
import { EditorialProjectPanel } from "../components/EditorialProjectPanel";
import "./projects-gallery.css";

const Projects = () => {
  // Exactly one active project panel; defaults to first project
  const [activeProjectId, setActiveProjectId] = useState(
    myProjects && myProjects.length > 0 ? myProjects[0].id : null
  );

  // Viewport tracking for desktop (>= 1100px) layout mode
  const [isDesktop, setIsDesktop] = useState(false);

  useEffect(() => {
    const mediaQuery = window.matchMedia("(min-width: 1100px)");
    setIsDesktop(mediaQuery.matches);

    const handler = (e) => {
      setIsDesktop(e.matches);
    };

    mediaQuery.addEventListener("change", handler);
    return () => mediaQuery.removeEventListener("change", handler);
  }, []);

  const handleSelect = (id) => {
    // Exactly one active panel; clicking it again keeps it open
    setActiveProjectId(id);
  };

  return (
    <section id="Projects" className="projects-gallery-section c-space section-spacing">
      <div className="projects-header-block">
        <p className="projects-kicker">Selected Work / 01&ndash;05</p>
        <h2 className="text-heading text-white">Featured Engineering Projects</h2>
        <p className="projects-intro">
          Full-stack architectures, data ingestion pipelines, and interactive web tools
          built with verified technical stories and production-tested boundaries.
        </p>
      </div>

      <div className="projects-gallery-container">
        <div className="projects-editorial-gallery">
          {myProjects.map((project, index) => (
            <EditorialProjectPanel
              key={project.id}
              project={project}
              index={index}
              isActive={activeProjectId === project.id}
              onSelect={handleSelect}
              isDesktop={isDesktop}
            />
          ))}
        </div>
      </div>
    </section>
  );
};

export default Projects;
