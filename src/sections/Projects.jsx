import React, { useEffect, useRef, useState } from "react";
import { myProjects } from "../constants";
import { EditorialProjectPanel } from "../components/EditorialProjectPanel";
import "./projects-gallery.css";

const Projects = () => {
  const sectionRef = useRef(null);
  // Exactly one active project panel; defaults to first project
  const [activeProjectId, setActiveProjectId] = useState(
    myProjects && myProjects.length > 0 ? myProjects[0].id : null
  );

  // Honor direct /#Projects fragment loads after SPA mount using CSS scroll-margin-top
  useEffect(() => {
    if (window.location.hash === "#Projects" && sectionRef.current) {
      sectionRef.current.scrollIntoView({ behavior: "auto", block: "start" });
    }
  }, []);

  const handleSelect = (id) => {
    // Exactly one active panel; activating it again keeps it open
    setActiveProjectId(id);
  };

  return (
    <section
      id="Projects"
      ref={sectionRef}
      className="projects-gallery-section c-space section-spacing"
    >
      <header className="projects-header-block">
        <div className="projects-header-lead">
          <div className="projects-kicker-row">
            <p className="projects-kicker">
              Selected Work / 01&ndash;{String(myProjects.length).padStart(2, "0")}
            </p>
            <span className="projects-kicker-rule" aria-hidden="true" />
          </div>
          <h2 id="projects-heading" className="projects-heading">
            Featured Engineering Projects
          </h2>
        </div>
        <p className="projects-intro">
          A selection of tools for clearer workflows, useful data, and better web experiences.
        </p>
      </header>

      <div className="projects-gallery-container">
        <div className="projects-editorial-gallery">
          {myProjects.map((project, index) => (
            <EditorialProjectPanel
              key={project.id}
              project={project}
              index={index}
              totalCount={myProjects.length}
              isActive={activeProjectId === project.id}
              onSelect={handleSelect}
            />
          ))}
        </div>
      </div>
    </section>
  );
};

export default Projects;
