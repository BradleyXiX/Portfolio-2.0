import { useState } from "react";

function isFinePointer() {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
    return false;
  }
  return window.matchMedia("(pointer: fine)").matches;
}

/**
 * Interactive 4-node architecture schematic rendered inside the Case-Study
 * Theater viewport when System X-Ray mode is active.
 */
export function ProjectSystemXRay({ project, projectIndex, shouldAnimate }) {
  const [selectedNodeId, setSelectedNodeId] = useState(null);
  const nodes = project?.xray?.nodes ?? [];
  const activeNode =
    nodes.find((node) => node.id === selectedNodeId) ?? nodes[0] ?? null;

  if (!activeNode) return null;

  const formattedProjectIndex = String(projectIndex + 1).padStart(2, "0");

  return (
    <div
      className="projects-xray-canvas"
      data-xray-animated={shouldAnimate ? "true" : "false"}
      aria-label={`${project.shortTitle || project.title} system architecture schematic`}
    >
      <div className="projects-xray-topbar">
        <span className="projects-xray-kicker">
          SYSTEM X-RAY // {formattedProjectIndex} ·{" "}
          {project.shortTitle || project.title}
        </span>
        <span className="projects-xray-flow">{project.xray.flowLabel}</span>
      </div>

      <div className="projects-xray-pipeline-wrap">
        <svg
          className="projects-xray-bus"
          viewBox="0 0 800 24"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          <line
            x1="48"
            y1="12"
            x2="752"
            y2="12"
            className="projects-xray-bus-base"
          />
          <line
            x1="48"
            y1="12"
            x2="752"
            y2="12"
            className={`projects-xray-bus-pulse${
              shouldAnimate ? " is-running" : ""
            }`}
          />
          <polygon points="244,8 252,12 244,16" className="projects-xray-arrow" />
          <polygon points="444,8 452,12 444,16" className="projects-xray-arrow" />
          <polygon points="644,8 652,12 644,16" className="projects-xray-arrow" />
        </svg>

        <div
          className="projects-xray-nodes"
          role="group"
          aria-label="Architecture subsystems"
        >
          {nodes.map((node) => {
            const isSelected = activeNode.id === node.id;
            return (
              <button
                key={node.id}
                type="button"
                data-xray-node={node.code}
                aria-pressed={isSelected}
                onClick={() => setSelectedNodeId(node.id)}
                onMouseEnter={() => {
                  if (isFinePointer()) setSelectedNodeId(node.id);
                }}
                className={`projects-xray-node${isSelected ? " is-selected" : ""}`}
              >
                <div className="projects-xray-node-head">
                  <span className="projects-xray-node-code">{node.code}</span>
                  <span className="projects-xray-node-layer">{node.layer}</span>
                </div>
                <span className="projects-xray-node-title">{node.title}</span>
                <span className="projects-xray-node-summary">{node.summary}</span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="projects-xray-inspector" aria-live="polite">
        <div className="projects-xray-inspector-meta">
          <span className="projects-xray-inspector-code">
            {activeNode.code} · {activeNode.layer}
          </span>
          <span className="projects-xray-inspector-title">
            {activeNode.title}
          </span>
        </div>
        <p className="projects-xray-inspector-spec">{activeNode.spec}</p>
      </div>
    </div>
  );
}
