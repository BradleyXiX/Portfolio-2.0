import { CONTACT_EMAIL, myProjects, mySocials } from "./index.js";

const projectById = (id) => myProjects.find((project) => project.id === id);

const socialById = (id) => mySocials.find((social) => social.id === id);

const supportGenius = projectById(2);
const insightScraper = projectById(1);
const clearGig = projectById(5);

export const ABOUT_SECTION = {
  id: "About",
  intro: {
    eyebrow: "ABOUT / BRADLEY CHIWO",
    heading: "Practical software. Thoughtful engineering.",
    summary:
      "Based in Nairobi. Building web applications, document-based AI tools, and useful data workflows.",
  },
  identity: {
    name: "Bradley Chiwo",
    bio: "I turn complicated workflows into clear, usable tools. My work spans web applications, document-based support tools, and data pipelines. I care about the details that make software easier to use, maintain, and hand over.",
    education: "B.Sc. Software Engineering · USIU-Africa · expected 2027",
    credential: {
      title: "AWS Certified Cloud Practitioner",
      linkLabel: "View certificate",
      href: "https://drive.google.com/file/d/1lX7ombsBq_W4ANiqEtVVGHfA9RCsvh45/view",
      issued: "17 Oct 2025",
      expires: "17 Oct 2028",
    },
    evidenceLink: {
      label: "Explore selected work",
      href: "#Projects",
    },
    illustration: {
      webp: "/assets/optimized/coding-pov.webp",
      fallback: "/assets/coding-pov.png",
      width: 1328,
      height: 813,
    },
  },
  collaboration: {
    label: "NAIROBI / UTC+3",
    copy: "Based in Kenya. Open to remote project conversations.",
    footnote: "Working-hour overlap agreed per project.",
  },
  workbench: {
    heading: "From scope to handover",
    helper: "A small interactive workbench. Drag the notes to explore.",
    resetLabel: "Reset notes",
    steps: [
      {
        id: "scope",
        number: "01",
        title: "Scope",
        description: "Define the goal, constraints, and a clear scope.",
        rotation: -3,
      },
      {
        id: "build",
        number: "02",
        title: "Build",
        description: "Build a focused solution around the workflow.",
        rotation: 2.5,
      },
      {
        id: "review",
        number: "03",
        title: "Review",
        description: "Test the important paths and review together.",
        rotation: -2,
      },
      {
        id: "handover",
        number: "04",
        title: "Handover",
        description: "Leave clear setup notes and practical next steps.",
        rotation: 3,
      },
    ],
    practicePrefix: "See it in practice:",
    practiceLinks: [
      {
        id: "document-qa",
        label: "document Q&A",
        projectTitle: supportGenius?.title ?? "SupportGenius AI",
        href: supportGenius?.href ?? "#Projects",
        source: supportGenius?.source ?? "",
      },
      {
        id: "lead-discovery",
        label: "lead discovery",
        projectTitle: insightScraper?.title ?? "InsightScraper (SaaS Foundry)",
        href: insightScraper?.href ?? "#Projects",
        source: insightScraper?.source ?? "",
      },
      {
        id: "project-estimates",
        label: "project estimates",
        projectTitle: clearGig?.title ?? "ClearGig",
        href: clearGig?.href ?? "#Projects",
        source: clearGig?.source ?? "",
      },
    ],
  },
  stack: {
    heading: "Tools I use",
    groups: [
      {
        id: "interfaces",
        label: "Interfaces",
        items: ["React", "Next.js", "TypeScript"],
      },
      {
        id: "services",
        label: "Services",
        items: ["Node.js / Express", "FastAPI", "PostgreSQL"],
      },
      {
        id: "ai-data",
        label: "AI & data",
        items: ["Document retrieval", "Playwright", "Python"],
      },
    ],
    orbitSkills: [
      { id: "react", label: "React", src: "/assets/logos/react.svg" },
      { id: "nextjs", label: "Next.js", src: "/assets/logos/nextjs-icon.svg" },
      {
        id: "typescript",
        label: "TypeScript",
        src: "/assets/logos/typescript-programming-language-icon.svg",
      },
      { id: "nodejs", label: "Node.js", src: "/assets/logos/node-js-icon.svg" },
      { id: "express", label: "Express", src: "/assets/logos/express-js-icon.svg" },
      { id: "fastapi", label: "FastAPI", src: "/assets/logos/fastapi-logo.svg" },
      { id: "python", label: "Python", src: "/assets/logos/python-logo.svg" },
      {
        id: "playwright",
        label: "Playwright",
        src: "/assets/logos/playwright-logo.svg",
      },
      {
        id: "tailwindcss",
        label: "Tailwind CSS",
        src: "/assets/logos/tailwindcss.svg",
      },
      { id: "git", label: "Git", src: "/assets/logos/git.svg" },
    ],
  },
  contactStrip: {
    heading: "Have a workflow in mind?",
    email: CONTACT_EMAIL,
    primaryAction: {
      label: "Discuss a project",
      href: `mailto:${CONTACT_EMAIL}`,
    },
    copyEmail: {
      payload: CONTACT_EMAIL,
      idleLabel: "Copy email",
      copiedLabel: "Email copied",
      errorMessage: "Couldn’t copy. Select the address below.",
    },
    links: [
      socialById("github"),
      socialById("linkedin"),
      socialById("whatsapp"),
    ].filter(Boolean),
  },
};
