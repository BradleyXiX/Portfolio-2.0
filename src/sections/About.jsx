import { useLayoutEffect, useRef } from "react";
import Card from "../components/Card";
import { Globe } from "../components/globe";
import CopyEmailButton from "../components/CopyEmailButton";
import { Frameworks } from "../components/Frameworks";
import { ABOUT_SECTION } from "../constants/aboutData";
import "./about-fieldbook.css";

const About = () => {
  const sectionRef = useRef(null);
  const workbenchRef = useRef(null);

  // When loaded directly at /#About, scroll synchronously after DOM mount so
  // the user lands at #About with navbar clearance and #Home stays offscreen.
  useLayoutEffect(() => {
    if (
      typeof window !== "undefined" &&
      window.location.hash === `#${ABOUT_SECTION.id}` &&
      sectionRef.current
    ) {
      sectionRef.current.scrollIntoView({ behavior: "instant", block: "start" });
    }
  }, []);

  const { intro, identity, collaboration, workbench, stack, contactStrip } =
    ABOUT_SECTION;

  return (
    <section
      ref={sectionRef}
      id={ABOUT_SECTION.id}
      className="c-space about-fieldbook"
      aria-labelledby="about-heading"
    >
      {/* Intro Row */}
      <header className="about-intro">
        <div className="about-intro-lead">
          <div className="about-eyebrow-row">
            <p className="about-eyebrow">{intro.eyebrow}</p>
            <span className="about-eyebrow-rule" aria-hidden="true" />
          </div>
          <h2 id="about-heading" className="about-heading">
            {intro.heading}
          </h2>
        </div>
        <p className="about-intro-summary">{intro.summary}</p>
      </header>

      {/* Main 12-Column Editorial Grid */}
      <div className="about-grid">
        {/* Row 1 Left: Bio + Credentials + Contained Illustration */}
        <article className="about-panel about-span-7">
          <div className="about-bio-layout">
            <div className="about-bio-content">
              <h3 className="about-name">{identity.name}</h3>
              <p className="about-bio-text">{identity.bio}</p>

              <div className="about-credentials">
                <p className="about-credential-line">{identity.education}</p>
                <p className="about-credential-line">
                  <span>{identity.credential.title}</span>
                  <a
                    href={identity.credential.href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="about-inline-link"
                  >
                    {identity.credential.linkLabel}{" "}
                    <span aria-hidden="true">↗</span>
                  </a>
                </p>
              </div>

              <div>
                <a
                  href={identity.evidenceLink.href}
                  className="about-text-link"
                >
                  {identity.evidenceLink.label}{" "}
                  <span aria-hidden="true">↗</span>
                </a>
              </div>
            </div>

            <figure className="about-bio-inset" aria-hidden="true">
              <picture>
                <source
                  srcSet={identity.illustration.webp}
                  type="image/webp"
                />
                <img
                  src={identity.illustration.fallback}
                  alt=""
                  width={identity.illustration.width}
                  height={identity.illustration.height}
                  loading="lazy"
                  decoding="async"
                />
              </picture>
            </figure>
          </div>
        </article>

        {/* Row 1 Right: Collaboration & Contained Live Globe */}
        <article className="about-panel about-panel-secondary about-span-5 about-collab-panel">
          <div>
            <p className="about-panel-kicker">{collaboration.label}</p>
            <p className="about-panel-copy">{collaboration.copy}</p>
          </div>

          <figure
            className="about-globe-stage"
            aria-label="Decorative interactive globe illustrating remote collaboration"
          >
            <Globe
              className="about-globe-frame"
              canvasClassName="size-full"
            />
          </figure>

          <p className="about-collab-footnote">{collaboration.footnote}</p>
        </article>

        {/* Row 2 Left: Interactive Workbench (Preserved Card Drag + Static List) */}
        <article className="about-panel about-span-7">
          <h3 className="about-section-title">{workbench.heading}</h3>
          <p className="about-panel-copy">{workbench.helper}</p>

          <div
            ref={workbenchRef}
            className="about-workbench-playfield"
            data-workbench-playfield
          >
            {workbench.steps.map((step) => (
              <Card
                key={step.id}
                containerRef={workbenchRef}
                className="about-workbench-note"
                style={{ rotate: `${step.rotation}deg` }}
              >
                <span className="about-note-tape" aria-hidden="true" />
                <span className="about-note-number">{step.number}</span>
                <span className="about-note-title">{step.title}</span>
              </Card>
            ))}
          </div>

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

        {/* Row 2 Right: Grouped Stack Text + Contained Live Frameworks Orbit */}
        <article className="about-panel about-panel-secondary about-span-5">
          <h3 className="about-section-title">{stack.heading}</h3>

          <div className="about-stack-body">
            <div className="about-stack-groups">
              {stack.groups.map((group) => (
                <div key={group.id} className="about-stack-group">
                  <h4 className="about-stack-label">{group.label}</h4>
                  <p className="about-stack-items">
                    {group.items.join(" · ")}
                  </p>
                </div>
              ))}
            </div>

            <div className="about-orbit-stage">
              <Frameworks
                skills={stack.orbitSkills}
                compact
                decorative
                className="relative flex size-full items-center justify-center"
              />
            </div>
          </div>
        </article>
      </div>

      {/* Final Row: Ruled Contact Strip */}
      <div className="about-contact-strip">
        <div className="about-contact-prompt">
          <h3 className="about-contact-heading">{contactStrip.heading}</h3>
          <p className="about-selectable-email">{contactStrip.email}</p>
        </div>

        <div className="about-contact-actions">
          <a
            href={contactStrip.primaryAction.href}
            className="about-primary-cta"
          >
            {contactStrip.primaryAction.label}{" "}
            <span aria-hidden="true">↗</span>
          </a>
          <CopyEmailButton className="about-copy-btn" />
        </div>

        <nav
          className="about-social-links"
          aria-label="Professional profiles"
        >
          {contactStrip.links.map((social) => (
            <a
              key={social.id}
              href={social.href}
              target="_blank"
              rel="noopener noreferrer"
              className="about-social-link"
            >
              {social.name} <span aria-hidden="true">↗</span>
            </a>
          ))}
        </nav>
      </div>
    </section>
  );
};

export default About;
