import React, { useState } from "react";
import { myProjects } from "../constants";
import { EditorialProjectPanel } from "../components/EditorialProjectPanel";
import "./projects-gallery.css";

const Projects = () => {
  // Exactly one active project panel; defaults to first project
  const [activeProjectId, setActiveProjectId] = useState(
    myProjects && myProjects.length > 0 ? myProjects[0].id : null
  );

  const handleSelect = (id) => {
    // Exactly one active panel; activating it again keeps it open
    setActiveProjectId(id);
  };

  return (
    <section id="Projects" className="projects-gallery-section c-space section-spacing">
      <div className="projects-header-block">
        <p className="projects-kicker">Selected Work / 01&ndash;05</p>
        <h2 className="text-heading text-white">Featured Engineering Projects</h2>
        <p className="projects-intro">
          A selection of tools for clearer workflows, useful data, and better web experiences.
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
            />
          ))}
        </div>
      </div>
    </section>
  );
};

export default Projects;
