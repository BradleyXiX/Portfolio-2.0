import React, { useState } from "react";

/**
 * EditorialProjectPanel
 * Renders an individual project panel within the editorial gallery.
 * In desktop mode (>= 1100px), inactive panels collapse into vertical numbered rails.
 * In mobile/tablet mode (< 1100px), panels stack vertically with accessible summary buttons.
 */
export const EditorialProjectPanel = ({
  project,
  index,
  isActive,
  onSelect,
  isDesktop,
}) => {
  const [imageFailed, setImageFailed] = useState(false);
  const formattedIndex = String(index + 1).padStart(2, "0");
  const panelId = `project-panel-${project.id}`;
  const buttonId = `project-trigger-${project.id}`;

  const handleKeyDown = (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      onSelect(project.id);
    }
  };

  // --- DESKTOP VIEWPORT (>= 1100px) ---
  if (isDesktop) {
    if (!isActive) {
      return (
        <div
          className="projects-gallery-item is-collapsed"
          role="region"
          aria-labelledby={buttonId}
        >
          <button
            id={buttonId}
            type="button"
            className="projects-rail-button"
            aria-expanded="false"
            aria-controls={panelId}
            onClick={() => onSelect(project.id)}
            onKeyDown={handleKeyDown}
            aria-label={`Open project ${formattedIndex}: ${project.title}`}
          >
            <span className="projects-rail-number">{formattedIndex}</span>
            <span className="projects-rail-title-wrap">{project.title}</span>
            <span className="projects-rail-indicator" aria-hidden="true" />
          </button>
        </div>
      );
    }

    // Active Desktop Panel
    return (
      <div
        id={panelId}
        className="projects-gallery-item is-active"
        role="region"
        aria-label={`${project.title} details`}
      >
        <div className="projects-expanded-content">
          <div className="projects-expanded-header">
            <div>
              <span className="projects-category-badge">
                <span aria-hidden="true">/</span> {formattedIndex} &mdash; {project.category}
              </span>
              <h3 className="projects-panel-title mt-1">{project.title}</h3>
            </div>
            <div className="projects-actions-row">
              {project.href ? (
                <a
                  href={project.href}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="projects-action-btn-primary"
                >
                  View project
                  <svg
                    className="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                    aria-hidden="true"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="2"
                      d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"
                    />
                  </svg>
                </a>
              ) : null}
              {project.source ? (
                <a
                  href={project.source}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="projects-action-btn-secondary"
                >
                  Source code
                  <svg
                    className="w-4 h-4"
                    fill="currentColor"
                    viewBox="0 0 24 24"
                    aria-hidden="true"
                  >
                    <path
                      fillRule="evenodd"
                      clipRule="evenodd"
                      d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z"
                    />
                  </svg>
                </a>
              ) : null}
            </div>
          </div>

          <div className="projects-expanded-body">
            <div className="projects-media-frame">
              {project.image && !imageFailed ? (
                <img
                  src={project.image}
                  alt={project.imageAlt || `${project.title} screenshot preview`}
                  width={project.imageDimensions?.width || 1440}
                  height={project.imageDimensions?.height || 900}
                  loading={index === 0 ? "eager" : "lazy"}
                  decoding="async"
                  onError={() => setImageFailed(true)}
                  className="projects-screenshot"
                />
              ) : (
                <div className="projects-media-fallback" role="img" aria-label="Preview image unavailable">
                  <span className="projects-media-fallback-title">{project.title}</span>
                  <span className="projects-media-fallback-text">Preview image temporarily unavailable</span>
                </div>
              )}
            </div>

            <div className="projects-detail-column">
              <p className="projects-description">{project.description}</p>
              
              {project.subDescription && project.subDescription.length > 0 ? (
                <ul className="projects-bullets">
                  {project.subDescription.map((bullet, bIdx) => (
                    <li key={bIdx} className="projects-bullet-item">
                      <span className="projects-bullet-dot" aria-hidden="true" />
                      <span>{bullet}</span>
                    </li>
                  ))}
                </ul>
              ) : null}

              {project.visibleStack && project.visibleStack.length > 0 ? (
                <div className="projects-stack-row mt-2">
                  {project.visibleStack.map((tech, tIdx) => (
                    <span key={tIdx} className="projects-stack-tag">
                      {tech}
                    </span>
                  ))}
                </div>
              ) : null}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // --- NARROW VIEWPORT (< 1100px) ---
  return (
    <div
      className={`projects-gallery-item ${isActive ? "is-active" : ""}`}
      role="region"
      aria-labelledby={buttonId}
    >
      <button
        id={buttonId}
        type="button"
        className="projects-stack-button"
        aria-expanded={isActive ? "true" : "false"}
        aria-controls={panelId}
        onClick={() => onSelect(project.id)}
        onKeyDown={handleKeyDown}
        aria-label={`${isActive ? "Collapse" : "Open"} project ${formattedIndex}: ${project.title}`}
      >
        <div className="projects-stack-info">
          <span className="projects-stack-number">{formattedIndex}</span>
          <span className="projects-stack-title">{project.title}</span>
          <span className="projects-stack-category">&bull; {project.category}</span>
        </div>
        <span className="projects-stack-icon" aria-hidden="true">
          {isActive ? "−" : "+"}
        </span>
      </button>

      {isActive ? (
        <div id={panelId} className="projects-expanded-content">
          <div className="projects-media-frame">
            {project.image && !imageFailed ? (
              <img
                src={project.image}
                alt={project.imageAlt || `${project.title} screenshot preview`}
                width={project.imageDimensions?.width || 1440}
                height={project.imageDimensions?.height || 900}
                loading={index === 0 ? "eager" : "lazy"}
                decoding="async"
                onError={() => setImageFailed(true)}
                className="projects-screenshot"
              />
            ) : (
              <div className="projects-media-fallback" role="img" aria-label="Preview image unavailable">
                <span className="projects-media-fallback-title">{project.title}</span>
                <span className="projects-media-fallback-text">Preview image temporarily unavailable</span>
              </div>
            )}
          </div>

          <div className="projects-detail-column">
            <p className="projects-description">{project.description}</p>

            {project.subDescription && project.subDescription.length > 0 ? (
              <ul className="projects-bullets">
                {project.subDescription.map((bullet, bIdx) => (
                  <li key={bIdx} className="projects-bullet-item">
                    <span className="projects-bullet-dot" aria-hidden="true" />
                    <span>{bullet}</span>
                  </li>
                ))}
              </ul>
            ) : null}

            {project.visibleStack && project.visibleStack.length > 0 ? (
              <div className="projects-stack-row">
                {project.visibleStack.map((tech, tIdx) => (
                  <span key={tIdx} className="projects-stack-tag">
                    {tech}
                  </span>
                ))}
              </div>
            ) : null}

            <div className="projects-actions-row">
              {project.href ? (
                <a
                  href={project.href}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="projects-action-btn-primary"
                >
                  View project
                  <svg
                    className="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                    aria-hidden="true"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="2"
                      d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"
                    />
                  </svg>
                </a>
              ) : null}
              {project.source ? (
                <a
                  href={project.source}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="projects-action-btn-secondary"
                >
                  Source code
                  <svg
                    className="w-4 h-4"
                    fill="currentColor"
                    viewBox="0 0 24 24"
                    aria-hidden="true"
                  >
                    <path
                      fillRule="evenodd"
                      clipRule="evenodd"
                      d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z"
                    />
                  </svg>
                </a>
              ) : null}
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};
