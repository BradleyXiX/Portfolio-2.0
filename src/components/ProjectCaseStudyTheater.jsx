import { useCallback, useRef, useState } from "react";
import {
  motion,
  useMotionValue,
  useReducedMotion,
  useSpring,
} from "motion/react";
import { ProjectSystemXRay } from "./ProjectSystemXRay";

const preloadedImages = new Set();

function preloadProjectImage(src) {
  if (!src || typeof Image === "undefined" || preloadedImages.has(src)) {
    return;
  }
  preloadedImages.add(src);
  const img = new Image();
  img.src = src;
}

function canUseFinePointerTilt() {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
    return false;
  }
  return (
    window.matchMedia("(pointer: fine)").matches &&
    window.matchMedia("(min-width: 1024px)").matches
  );
}

function getDeploymentBadge(deployment, renderWarmState) {
  if (!deployment) return null;
  if (deployment.mode === "cold-wake") {
    if (renderWarmState === "attempted") {
      return {
        tone: "attempted",
        label: deployment.labelAttempted || "Render · Pre-warm requested",
      };
    }
    if (renderWarmState === "warming") {
      return {
        tone: "warming",
        label: deployment.labelWarming || "Render · Waking instance",
      };
    }
    return {
      tone: "idle",
      label: deployment.labelIdle || "Render · On-demand instance",
    };
  }
  return {
    tone: "instant",
    label: deployment.label || "Vercel Edge · Instant",
  };
}

export function ProjectCaseStudyTheater({
  projects,
  activeProjectId,
  onSelectProject,
  renderWarmState,
  shouldAnimate,
}) {
  const [viewMode, setViewMode] = useState("live");
  const [failedImageIds, setFailedImageIds] = useState({});
  const prefersReducedMotion = useReducedMotion();
  const tabRefs = useRef(new Map());
  const stageShellRef = useRef(null);

  const rawRotateX = useMotionValue(0);
  const rawRotateY = useMotionValue(0);
  const rotateX = useSpring(rawRotateX, { stiffness: 260, damping: 28 });
  const rotateY = useSpring(rawRotateY, { stiffness: 260, damping: 28 });

  const activeIndex = Math.max(
    0,
    projects.findIndex((p) => p.id === activeProjectId)
  );
  const activeProject = projects[activeIndex] || projects[0];

  const handleStagePointerMove = useCallback(
    (event) => {
      if (prefersReducedMotion || !shouldAnimate || !canUseFinePointerTilt()) {
        return;
      }
      const el = stageShellRef.current;
      if (!el) return;
      const rect = el.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) return;

      const px = Math.min(1, Math.max(0, (event.clientX - rect.left) / rect.width));
      const py = Math.min(1, Math.max(0, (event.clientY - rect.top) / rect.height));

      rawRotateX.set((0.5 - py) * 4.2);
      rawRotateY.set((px - 0.5) * 4.8);
      el.style.setProperty("--stage-mx", `${(px * 100).toFixed(1)}%`);
      el.style.setProperty("--stage-my", `${(py * 100).toFixed(1)}%`);
    },
    [prefersReducedMotion, rawRotateX, rawRotateY, shouldAnimate]
  );

  const handleStagePointerLeave = useCallback(() => {
    rawRotateX.set(0);
    rawRotateY.set(0);
  }, [rawRotateX, rawRotateY]);

  const handleTabKeyDown = useCallback(
    (event, currentIndex) => {
      if (!projects.length) return;
      let nextIndex = null;
      if (event.key === "ArrowDown" || event.key === "ArrowRight") {
        nextIndex = (currentIndex + 1) % projects.length;
      } else if (event.key === "ArrowUp" || event.key === "ArrowLeft") {
        nextIndex = (currentIndex - 1 + projects.length) % projects.length;
      } else if (event.key === "Home") {
        nextIndex = 0;
      } else if (event.key === "End") {
        nextIndex = projects.length - 1;
      }
      if (nextIndex === null) return;

      event.preventDefault();
      const targetProject = projects[nextIndex];
      onSelectProject(targetProject.id);
      preloadProjectImage(targetProject.image);
      const nextBtn = tabRefs.current.get(targetProject.id);
      if (nextBtn) {
        nextBtn.focus();
      }
    },
    [onSelectProject, projects]
  );

  if (!activeProject) return null;

  const formattedActiveIndex = String(activeIndex + 1).padStart(2, "0");
  const deployBadge = getDeploymentBadge(
    activeProject.deployment,
    renderWarmState
  );
  const hasImageFailed = Boolean(failedImageIds[activeProject.id]);

  return (
    <div className="projects-theater-grid">
      {/* Left Command Index Rail (vertical on desktop, horizontal strip on <1024px) */}
      <div
        className="projects-rail"
        role="tablist"
        aria-label="Featured engineering projects"
      >
        {projects.map((project, index) => {
          const isActive = project.id === activeProject.id;
          const formattedNumber = String(index + 1).padStart(2, "0");

          return (
            <button
              key={project.id}
              id={`project-trigger-${project.id}`}
              ref={(node) => {
                if (node) tabRefs.current.set(project.id, node);
                else tabRefs.current.delete(project.id);
              }}
              type="button"
              role="tab"
              aria-selected={isActive}
              aria-controls="project-stage-panel"
              tabIndex={isActive ? 0 : -1}
              onClick={() => onSelectProject(project.id)}
              onKeyDown={(e) => handleTabKeyDown(e, index)}
              onMouseEnter={() => preloadProjectImage(project.image)}
              onFocus={() => preloadProjectImage(project.image)}
              className={`projects-rail-tab${isActive ? " is-active" : ""}`}
            >
              {isActive ? (
                <motion.span
                  layoutId="projects-rail-bar"
                  aria-hidden="true"
                  className="projects-rail-indicator"
                  transition={
                    prefersReducedMotion
                      ? { duration: 0 }
                      : { type: "spring", stiffness: 420, damping: 36 }
                  }
                />
              ) : null}

              <span className="projects-rail-num">{formattedNumber}</span>
              <span className="projects-rail-body">
                <span className="projects-rail-title">
                  {project.shortTitle || project.title}
                </span>
                <span className="projects-rail-meta">
                  {project.railTag || project.category}
                </span>
              </span>
              <span className="projects-rail-arrow" aria-hidden="true">
                {isActive ? "Active" : "Inspect"}
              </span>
            </button>
          );
        })}
      </div>

      {/* Right Unified Case-Study Stage */}
      <div
        id="project-stage-panel"
        role="tabpanel"
        aria-labelledby={`project-trigger-${activeProject.id}`}
        className="projects-stage-perspective"
      >
        <motion.article
          ref={stageShellRef}
          onPointerMove={handleStagePointerMove}
          onPointerLeave={handleStagePointerLeave}
          style={
            prefersReducedMotion
              ? undefined
              : {
                  rotateX,
                  rotateY,
                  transformStyle: "preserve-3d",
                }
          }
          className="projects-stage-shell"
        >
          {/* Band 1: Instrument Chrome Toolbar */}
          <div className="projects-chrome-bar">
            <div className="projects-chrome-left">
              <div className="projects-chrome-dots" aria-hidden="true">
                <span />
                <span />
                <span />
              </div>
              <span className="projects-chrome-host">
                {activeProject.hostDisplay || activeProject.shortTitle}
              </span>
              {deployBadge ? (
                <span
                  className={`projects-deploy-pill is-${deployBadge.tone}`}
                  data-deploy-tone={deployBadge.tone}
                >
                  <span className="projects-deploy-led" aria-hidden="true" />
                  <span>{deployBadge.label}</span>
                </span>
              ) : null}
            </div>

            <div
              className="projects-mode-switch"
              role="group"
              aria-label="Project inspection mode"
            >
              <button
                type="button"
                data-mode-btn="live"
                aria-pressed={viewMode === "live"}
                onClick={() => setViewMode("live")}
                className={`projects-mode-btn${
                  viewMode === "live" ? " is-active" : ""
                }`}
              >
                {viewMode === "live" ? (
                  <motion.span
                    layoutId="projects-view-pill"
                    aria-hidden="true"
                    className="projects-mode-pill"
                    transition={
                      prefersReducedMotion
                        ? { duration: 0 }
                        : { type: "spring", stiffness: 460, damping: 36 }
                    }
                  />
                ) : null}
                <span className="projects-mode-label">Live UI</span>
              </button>

              <button
                type="button"
                data-mode-btn="xray"
                aria-pressed={viewMode === "xray"}
                onClick={() => setViewMode("xray")}
                className={`projects-mode-btn${
                  viewMode === "xray" ? " is-active" : ""
                }`}
              >
                {viewMode === "xray" ? (
                  <motion.span
                    layoutId="projects-view-pill"
                    aria-hidden="true"
                    className="projects-mode-pill"
                    transition={
                      prefersReducedMotion
                        ? { duration: 0 }
                        : { type: "spring", stiffness: 460, damping: 36 }
                    }
                  />
                ) : null}
                <span className="projects-mode-label">System X-Ray</span>
              </button>
            </div>
          </div>

          {/* Band 2: Viewport Frame (Live UI Screenshot OR System X-Ray Schematic) */}
          <div className="projects-viewport-pad">
            <div
              key={`${activeProject.id}-${viewMode}`}
              className={`projects-viewport-inner ${
                viewMode === "xray" ? "is-xray" : "is-live"
              }`}
            >
              {viewMode === "live" ? (
                activeProject.image && !hasImageFailed ? (
                  <img
                    src={activeProject.image}
                    alt={
                      activeProject.imageAlt || `${activeProject.title} preview`
                    }
                    width={activeProject.imageDimensions?.width || 1440}
                    height={activeProject.imageDimensions?.height || 900}
                    loading={activeIndex === 0 ? "eager" : "lazy"}
                    decoding="async"
                    onError={() =>
                      setFailedImageIds((prev) => ({
                        ...prev,
                        [activeProject.id]: true,
                      }))
                    }
                    className="projects-stage-image"
                  />
                ) : (
                  <div
                    className="projects-media-fallback"
                    role="img"
                    aria-label="Preview image unavailable"
                  >
                    <span className="projects-media-fallback-title">
                      {activeProject.title}
                    </span>
                    <span className="projects-media-fallback-text">
                      Preview image temporarily unavailable
                    </span>
                  </div>
                )
              ) : (
                <ProjectSystemXRay
                  key={activeProject.id}
                  project={activeProject}
                  projectIndex={activeIndex}
                  shouldAnimate={shouldAnimate && !prefersReducedMotion}
                />
              )}
            </div>
          </div>

          {/* Band 3: 3-Column Ruled Engineering Proof Strip */}
          {activeProject.proofMetrics && activeProject.proofMetrics.length > 0 ? (
            <dl className="projects-proof-strip">
              {activeProject.proofMetrics.map((metric) => (
                <div key={metric.label} className="projects-proof-cell">
                  <dt className="projects-proof-label">{metric.label}</dt>
                  <dd className="projects-proof-value">{metric.value}</dd>
                </div>
              ))}
            </dl>
          ) : null}

          {/* Band 4: Story, Visual SVG Stack Dock & Actions */}
          <div className="projects-story-footer">
            <div className="projects-story-top">
              <div className="projects-story-heading">
                <p className="projects-stage-kicker">
                  <span aria-hidden="true">/</span> {formattedActiveIndex} ·{" "}
                  {activeProject.category}
                </p>
                <h3 className="projects-stage-title">{activeProject.title}</h3>
              </div>

              <div className="projects-actions-row">
                {activeProject.href ? (
                  <a
                    href={activeProject.href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="projects-action-btn-primary"
                  >
                    <span>View live project</span>
                    <svg
                      className="projects-action-arrow"
                      viewBox="0 0 20 20"
                      fill="none"
                      stroke="currentColor"
                      aria-hidden="true"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth="1.75"
                        d="M5.5 14.5L14.5 5.5M7 5.5h7.5V13"
                      />
                    </svg>
                  </a>
                ) : null}
                {activeProject.source ? (
                  <a
                    href={activeProject.source}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="projects-action-btn-secondary"
                  >
                    <svg
                      className="projects-action-github"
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
                    <span>Source code</span>
                  </a>
                ) : null}
              </div>
            </div>

            <p className="projects-description">{activeProject.description}</p>

            {/* Visual SVG Stack Dock */}
            {activeProject.tags && activeProject.tags.length > 0 ? (
              <ul
                className="projects-stack-dock"
                aria-label="Technologies used"
              >
                {activeProject.tags.map((tag) => (
                  <li key={tag.id} className="projects-stack-chip">
                    {tag.path ? (
                      <img
                        src={tag.path}
                        alt=""
                        width={16}
                        height={16}
                        loading="lazy"
                        decoding="async"
                        className="projects-stack-icon"
                      />
                    ) : null}
                    <span>{tag.name}</span>
                  </li>
                ))}
              </ul>
            ) : null}

            {/* Native Disclosure for Verified Engineering Details */}
            {activeProject.subDescription &&
            activeProject.subDescription.length > 0 ? (
              <details className="projects-details-disclosure">
                <summary className="projects-details-summary">
                  <span>Implementation notes</span>
                  <svg
                    className="projects-disclosure-icon"
                    width="15"
                    height="15"
                    viewBox="0 0 16 16"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="1.75"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    aria-hidden="true"
                  >
                    <path d="M6 3.5L10.5 8 6 12.5" />
                  </svg>
                </summary>
                <div className="projects-details-content">
                  <ul className="projects-bullets">
                    {activeProject.subDescription.map((bullet, bIdx) => (
                      <li key={bIdx} className="projects-bullet-item">
                        <span className="projects-bullet-num" aria-hidden="true">
                          {String(bIdx + 1).padStart(2, "0")}
                        </span>
                        <span>{bullet}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </details>
            ) : null}
          </div>
        </motion.article>
      </div>
    </div>
  );
}
