import { useCallback, useEffect, useRef, useState } from "react";
import { animate, useMotionValue, useReducedMotion } from "motion/react";
import Card from "./Card";

const NUDGE_STEP_PX = 24;
const EDGE_INSET_PX = 10;

function computeBounds(noteEl, containerEl, currentX = 0, currentY = 0) {
  if (!noteEl || !containerEl) return null;
  const nr = noteEl.getBoundingClientRect();
  const cr = containerEl.getBoundingClientRect();
  if (cr.width <= 0 || cr.height <= 0 || nr.width <= 0 || nr.height <= 0) {
    return null;
  }

  const restLeft = nr.left - cr.left - currentX;
  const restTop = nr.top - cr.top - currentY;

  const minX = Math.min(0, EDGE_INSET_PX - restLeft);
  const maxX = Math.max(0, cr.width - EDGE_INSET_PX - (restLeft + nr.width));
  const minY = Math.min(0, EDGE_INSET_PX - restTop);
  const maxY = Math.max(0, cr.height - EDGE_INSET_PX - (restTop + nr.height));

  return { minX, maxX, minY, maxY };
}

function clamp(val, min, max) {
  return Math.max(min, Math.min(max, val));
}

function WorkbenchNote({
  step,
  containerRef,
  isSelected,
  onSelect,
  registerController,
}) {
  const noteRef = useRef(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const prefersReducedMotion = useReducedMotion();
  const [constraints, setConstraints] = useState({
    left: 0,
    right: 0,
    top: 0,
    bottom: 0,
  });

  const syncBoundsAndClamp = useCallback(() => {
    const bounds = computeBounds(
      noteRef.current,
      containerRef.current,
      x.get(),
      y.get()
    );
    if (!bounds) return;
    setConstraints({
      left: bounds.minX,
      right: bounds.maxX,
      top: bounds.minY,
      bottom: bounds.maxY,
    });
    const nextX = clamp(x.get(), bounds.minX, bounds.maxX);
    const nextY = clamp(y.get(), bounds.minY, bounds.maxY);
    if (nextX !== x.get()) x.jump(nextX);
    if (nextY !== y.get()) y.jump(nextY);
  }, [containerRef, x, y]);

  const nudge = useCallback(
    (dx, dy) => {
      const bounds = computeBounds(
        noteRef.current,
        containerRef.current,
        x.get(),
        y.get()
      );
      if (!bounds) return { moved: false, x: 0, y: 0 };
      const targetX = clamp(x.get() + dx, bounds.minX, bounds.maxX);
      const targetY = clamp(y.get() + dy, bounds.minY, bounds.maxY);
      const moved =
        Math.abs(targetX - x.get()) > 0.5 || Math.abs(targetY - y.get()) > 0.5;
      if (prefersReducedMotion) {
        x.jump(targetX);
        y.jump(targetY);
      } else {
        animate(x, targetX, { duration: 0.16, ease: "easeOut" });
        animate(y, targetY, { duration: 0.16, ease: "easeOut" });
      }
      return { moved, x: Math.round(targetX), y: Math.round(targetY) };
    },
    [containerRef, prefersReducedMotion, x, y]
  );

  const reset = useCallback(() => {
    if (prefersReducedMotion) {
      x.jump(0);
      y.jump(0);
    } else {
      animate(x, 0, { duration: 0.2, ease: "easeOut" });
      animate(y, 0, { duration: 0.2, ease: "easeOut" });
    }
  }, [prefersReducedMotion, x, y]);

  useEffect(() => {
    syncBoundsAndClamp();
    registerController(step.id, {
      clampToBounds: syncBoundsAndClamp,
      nudge,
      reset,
    });
    return () => registerController(step.id, null);
  }, [nudge, registerController, reset, step.id, syncBoundsAndClamp]);

  return (
    <Card
      ref={noteRef}
      dragConstraints={constraints}
      className={`about-workbench-note${isSelected ? " is-selected" : ""}`}
      x={x}
      y={y}
      rotate={step.rotation}
      data-note-id={step.id}
      onPointerDown={() => {
        syncBoundsAndClamp();
        onSelect(step.id);
      }}
      onDragEnd={syncBoundsAndClamp}
    >
      <span className="about-note-tape" aria-hidden="true" />
      <span className="about-note-number">{step.number}</span>
      <span className="about-note-title">{step.title}</span>
    </Card>
  );
}

const AboutWorkbench = ({ workbench }) => {
  const playfieldRef = useRef(null);
  const controllersRef = useRef(new Map());
  const [selectedId, setSelectedId] = useState(workbench.steps[0]?.id ?? "scope");
  const [announcement, setAnnouncement] = useState("");

  const registerController = useCallback((id, api) => {
    if (api) {
      controllersRef.current.set(id, api);
    } else {
      controllersRef.current.delete(id);
    }
  }, []);

  useEffect(() => {
    const el = playfieldRef.current;
    if (!el) return undefined;

    const clampAll = () => {
      controllersRef.current.forEach((ctrl) => ctrl.clampToBounds());
    };

    if (typeof ResizeObserver === "undefined") {
      window.addEventListener("resize", clampAll);
      return () => window.removeEventListener("resize", clampAll);
    }

    const observer = new ResizeObserver(clampAll);
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  const selectedStep =
    workbench.steps.find((s) => s.id === selectedId) ?? workbench.steps[0];

  const handleNudge = (dx, dy, directionLabel) => {
    const ctrl = controllersRef.current.get(selectedId);
    if (!ctrl) return;
    const res = ctrl.nudge(dx, dy);
    if (res.moved) {
      setAnnouncement(
        `Moved ${selectedStep.number} ${selectedStep.title} ${directionLabel}.`
      );
    } else {
      setAnnouncement(
        `${selectedStep.number} ${selectedStep.title} reached the ${directionLabel} edge of the workbench.`
      );
    }
  };

  const handleReset = () => {
    controllersRef.current.forEach((ctrl) => ctrl.reset());
    setAnnouncement("Notes reset to starting positions.");
  };

  return (
    <article className="about-panel about-span-7">
      <h3 className="about-section-title">{workbench.heading}</h3>
      <p className="about-panel-copy">{workbench.helper}</p>

      <div
        ref={playfieldRef}
        className="about-workbench-playfield"
        data-workbench-playfield
      >
        {workbench.steps.map((step) => (
          <WorkbenchNote
            key={step.id}
            step={step}
            containerRef={playfieldRef}
            isSelected={selectedId === step.id}
            onSelect={setSelectedId}
            registerController={registerController}
          />
        ))}
      </div>

      <details className="about-arrange-disclosure">
        <summary className="about-arrange-summary">Arrange notes</summary>
        <div className="about-arrange-panel">
          <div
            className="about-arrange-group"
            role="group"
            aria-label="Select note to move"
          >
            {workbench.steps.map((step) => (
              <button
                key={step.id}
                type="button"
                className={`about-arrange-chip${
                  selectedId === step.id ? " is-active" : ""
                }`}
                aria-pressed={selectedId === step.id}
                onClick={() => {
                  setSelectedId(step.id);
                  setAnnouncement(`Selected ${step.number} ${step.title}.`);
                }}
              >
                {step.number} {step.title}
              </button>
            ))}
          </div>

          <div
            className="about-arrange-actions"
            role="group"
            aria-label={`Move ${selectedStep.number} ${selectedStep.title}`}
          >
            <button
              type="button"
              className="about-arrange-btn"
              onClick={() => handleNudge(-NUDGE_STEP_PX, 0, "left")}
            >
              Move left
            </button>
            <button
              type="button"
              className="about-arrange-btn"
              onClick={() => handleNudge(0, -NUDGE_STEP_PX, "up")}
            >
              Move up
            </button>
            <button
              type="button"
              className="about-arrange-btn"
              onClick={() => handleNudge(0, NUDGE_STEP_PX, "down")}
            >
              Move down
            </button>
            <button
              type="button"
              className="about-arrange-btn"
              onClick={() => handleNudge(NUDGE_STEP_PX, 0, "right")}
            >
              Move right
            </button>
            <button
              type="button"
              className="about-arrange-btn about-arrange-reset"
              onClick={handleReset}
            >
              {workbench.resetLabel}
            </button>
          </div>

          <p
            role="status"
            aria-live="polite"
            aria-atomic="true"
            className="about-arrange-status"
          >
            {announcement}
          </p>
        </div>
      </details>

      <ol className="about-process-list">
        {workbench.steps.map((step) => (
          <li key={step.id} className="about-process-item">
            <span className="about-process-num">{step.number}</span>
            <span>
              <strong>{step.title}</strong> — {step.description}
            </span>
          </li>
        ))}
      </ol>

      <p className="about-practice-line">
        {workbench.practicePrefix}{" "}
        {workbench.practiceLinks.map((item, idx) => (
          <span key={item.id}>
            <a
              href={item.href}
              target="_blank"
              rel="noopener noreferrer"
              className="about-inline-link"
            >
              {item.label}
            </a>
            {idx < workbench.practiceLinks.length - 2
              ? ", "
              : idx === workbench.practiceLinks.length - 2
                ? ", and "
                : "."}
          </span>
        ))}
      </p>
    </article>
  );
};

export default AboutWorkbench;
