import React, { useState } from "react";

/**
 * EditorialProjectPanel
 * Renders a single persistent panel with:
 * 1. A persistent real button trigger that remains in the DOM at all times, across active/inactive states and all viewports.
 * 2. A persistent content region shell with stable ID matching aria-controls.
 * 3. Inactive regions are hidden visually and from keyboard/screen-readers (hidden attribute + inert={!isActive}).
 * 4. Dedicated inner content wrapper (.projects-expanded-inner) with 150ms CSS opacity fade animation for immediate content availability without interaction delay.
 * 5. Expanded content prioritizes screenshot, title, short description, up to 3 visible stack tags, and two external actions.
 * 6. Detailed implementation bullets are housed in an optional native <details> disclosure.
 */
export const EditorialProjectPanel = ({
  project,
  index,
  isActive,
  onSelect,
}) => {
  const [imageFailed, setImageFailed] = useState(false);
  const formattedIndex = String(index + 1).padStart(2, "0");
  const panelId = `project-panel-${project.id}`;
  const buttonId = `project-trigger-${project.id}`;

  // Limit visible stack to at most 3 items
  const primaryStack = project.visibleStack ? project.visibleStack.slice(0, 3) : [];
  const extraStack = project.visibleStack && project.visibleStack.length > 3 ? project.visibleStack.slice(3) : [];

  return (
    <div
      className={`projects-gallery-item ${isActive ? "is-active" : "is-collapsed"}`}
      role="region"
      aria-labelledby={buttonId}
    >
      {/*
        Single persistent selector button across all viewports and states.
        Native click handler automatically handles Enter and Space without manual keydown handlers.
      */}
      <button
        id={buttonId}
        type="button"
        className="projects-panel-trigger"
        aria-expanded={isActive ? "true" : "false"}
        aria-controls={panelId}
        onClick={() => onSelect(project.id)}
        aria-label={`Project ${formattedIndex}: ${project.title}`}
      >
        <div className="projects-trigger-content">
          <span className="projects-trigger-number">{formattedIndex}</span>
          <span className="projects-trigger-title">{project.title}</span>
          <span className="projects-trigger-category" aria-hidden="true">
            &bull; {project.category}
          </span>
        </div>
        <span className="projects-trigger-state" aria-hidden="true">
          {isActive ? "Selected" : "Open"}
        </span>
      </button>

      {/*
        Single persistent content region shell linked to trigger's aria-controls.
        When inactive, hidden attribute and React 19 boolean inert ensure visual, keyboard, and accessibility exclusion.
      */}
      <div
        id={panelId}
        className="projects-panel-content-region"
        hidden={!isActive}
        inert={!isActive}
      >
        {isActive ? (
          <div className="projects-expanded-inner">
            {/* Prominent Media Frame with reserved 16:10 aspect ratio */}
            <div className="projects-media-frame">
              {project.image && !imageFailed ? (
                <img
                  src={project.image}
                  alt={project.imageAlt || `${project.title} preview`}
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

            {/* Concise Story, Capped Stack, and Action Links */}
            <div className="projects-story-block">
              <div className="projects-story-header">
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

              <p className="projects-description">{project.description}</p>

              {/* At most 3 visible technology labels */}
              {primaryStack.length > 0 ? (
                <div className="projects-stack-row">
                  {primaryStack.map((tech, tIdx) => (
                    <span key={tIdx} className="projects-stack-tag">
                      {tech}
                    </span>
                  ))}
                  {extraStack.length > 0 ? (
                    <span className="projects-stack-more">
                      +{extraStack.length} more
                    </span>
                  ) : null}
                </div>
              ) : null}

              {/* Optional Native Disclosure for Verified Engineering Details */}
              {project.subDescription && project.subDescription.length > 0 ? (
                <details className="projects-details-disclosure">
                  <summary className="projects-details-summary">
                    <span>Engineering implementation details</span>
                    <span className="projects-disclosure-icon" aria-hidden="true">&rsaquo;</span>
                  </summary>
                  <div className="projects-details-content">
                    <ul className="projects-bullets">
                      {project.subDescription.map((bullet, bIdx) => (
                        <li key={bIdx} className="projects-bullet-item">
                          <span className="projects-bullet-dot" aria-hidden="true" />
                          <span>{bullet}</span>
                        </li>
                      ))}
                    </ul>
                    {extraStack.length > 0 ? (
                      <div className="projects-extra-stack mt-3">
                        <span className="text-xs text-neutral-400">Additional technologies: </span>
                        <span className="text-xs text-neutral-300">{extraStack.join(", ")}</span>
                      </div>
                    ) : null}
                  </div>
                </details>
              ) : null}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
};
