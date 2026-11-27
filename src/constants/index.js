export const myProjects = [
  {
    id: 1,
    title: "InsightScraper (SaaS Foundry)",
    category: "B2B Lead Discovery & Signal Extraction",
    description: "An automated lead generation workflow that extracts business listings, measures site signals, and generates evidence-grounded outreach drafts.",
    subDescription: [
      "Extracts local business listings across target locations with measured website signals across mobile load speed, HTTPS status, chat presence, and website availability.",
      "Generates evidence-backed outreach drafts using deterministic rule templates rather than LLM text generation.",
      "Provides an open read-only public sample (/demo) with masked contacts alongside an exportable lead review table.",
      "Scaffolds tenant isolation, credit tracking, and Stripe billing lifecycle components within a Next.js and FastAPI application structure."
    ],
    href: "https://insight-scraper.vercel.app/",
    source: "https://github.com/BradleyXiX/Insight-Scraper",
    logo: "",
    image: "/assets/projects/insight-scraper.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "InsightScraper demo view showing ranked local business leads with measured speed and signal weakness chips",
    visibleStack: ["Next.js", "FastAPI", "PostgreSQL", "Playwright", "Clerk", "Stripe"],
    tags: [
      { id: 1, name: "Next JS", path: "/assets/logos/nextjs-icon.svg" },
      { id: 2, name: "FastAPI", path: "/assets/logos/fastapi-logo.svg" },
      { id: 3, name: "PostgreSQL", path: "/assets/logos/postgresql-logo" },
      { id: 4, name: "Playwright", path: "/assets/logos/playwright-logo.svg" },
      { id: 5, name: "Clerk", path: "/assets/logos/clerk-logo.svg" },
      { id: 6, name: "Stripe", path: "/assets/logos/stripe.svg" }
    ],
    evidenceRef: "Insight-Scraper/docs/assets/demo-desktop.png",
  },
  {
    id: 2,
    title: "SupportGenius AI",
    category: "Document Q&A & Support Console",
    description: "A customer support console combining vector retrieval over indexed business documents with server-configured model options.",
    subDescription: [
      "Serves an interactive Signal Desk interface backed by Node.js and Express 5 for document-grounded question answering.",
      "Performs semantic document chunk retrieval using in-memory vector embeddings and cosine similarity scoring.",
      "Supports server-configured provider options across OpenAI, Google Gemini, and local Ollama model endpoints.",
      "Manages anonymous cookie-backed session context with explicit session reset via POST /session."
    ],
    href: "https://supportgenius-ai.onrender.com/",
    source: "https://github.com/BradleyXiX/supportgeniusai",
    logo: "",
    image: "/assets/projects/supportgenius-ai.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "SupportGenius AI Signal Desk console showing operator interface with active customer inquiry and grounded answer dialogue",
    visibleStack: ["Node.js", "Express", "Vector Embeddings", "OpenAI API", "Gemini API", "JavaScript"],
    tags: [
      { id: 1, name: "NodeJS", path: "/assets/logos/node-js-icon.svg" },
      { id: 2, name: "Express", path: "/assets/logos/express-js-icon.svg" },
      { id: 3, name: "LLM APIs", path: "/assets/logos/chatgpt-logo.svg" },
      { id: 4, name: "Vector Search", path: "/assets/logos/db-logo.svg" }
    ],
    evidenceRef: "SupportGeniusAI/docs/design-v3/screenshots/console-answered-1440.png",
  },
  {
    id: 3,
    title: "Showtime",
    category: "Entertainment Ticketing & Reservations",
    description: "A full-stack movie discovery and seat reservation platform featuring interactive hall selection, scheduling, and Stripe checkout.",
    subDescription: [
      "Features interactive seat selection grids, film scheduling exploration, and user booking history tracking.",
      "Includes an administrative management portal for screening schedules, hall seating configurations, and booking status.",
      "Uses Mongoose session transactions (withTransaction) with read-before-write occupancy checks to prevent duplicate seat reservations.",
      "Integrates Express REST controllers with React front-end state and Stripe Checkout session creation."
    ],
    href: "https://showtime-client-navy.vercel.app/",
    source: "https://github.com/BradleyXiX/showtime",
    logo: "",
    image: "/assets/projects/showtime.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "Showtime movie reservation interface displaying featured-film hero banner, active screening dates, and movie cards",
    visibleStack: ["React", "Node.js", "Express", "MongoDB", "TailwindCSS"],
    tags: [
      { id: 1, name: "React", path: "/assets/logos/react.svg" },
      { id: 2, name: "NodeJS", path: "/assets/logos/node-js-icon.svg" },
      { id: 3, name: "Express", path: "/assets/logos/express-js-icon.svg" },
      { id: 4, name: "MongoDB", path: "/assets/logos/mongodb-icon.svg" }
    ],
    evidenceRef: "https://showtime-client-navy.vercel.app/ (live verified at 1440x1000, preserved Showtime.png original in public/assets/projects/)",
  },
  {
    id: 4,
    title: "DataTurf",
    category: "Sports Analytics & Data Aggregation",
    description: "A full-stack sports statistics aggregator and analytics dashboard displaying league tables, match traces, and team comparisons.",
    subDescription: [
      "Ingests sports statistics through Python scraping pipelines and structures league tables and match histories in PostgreSQL.",
      "Built with Next.js (App Router) featuring sortable league standings, head-to-head team comparison modal, and fixture traces.",
      "Provides an explicit demo route (/?demo=true) with bundled EPL sample data when upstream provider snapshots are unavailable.",
      "Implements client and server data loading with defensive fallback states and transparent sample-data notification banners."
    ],
    href: "https://data-turf.vercel.app/?demo=true",
    source: "https://github.com/BradleyXiX/dataturf",
    logo: "",
    image: "/assets/projects/dataturf.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "DataTurf sports studio demo view displaying top sample notification banner, stadium graphic, and head-to-head matchup selectors",
    visibleStack: ["Next.js", "React", "TypeScript", "TailwindCSS", "PostgreSQL", "Python"],
    tags: [
      { id: 1, name: "Next JS", path: "/assets/logos/nextjs-icon.svg" },
      { id: 2, name: "React", path: "/assets/logos/react.svg" },
      { id: 3, name: "TypeScript", path: "/assets/logos/typescript-programming-language-icon.svg" },
      { id: 4, name: "TailwindCSS", path: "/assets/logos/tailwindcss.svg" },
      { id: 5, name: "PostgreSQL", path: "/assets/logos/postgresql-logo" },
      { id: 6, name: "Python", path: "/assets/logos/python-logo.svg" }
    ],
    evidenceRef: "https://data-turf.vercel.app/?demo=true (live capture at 1440x1000 cropped to 1440x900)",
  },
  {
    id: 5,
    title: "ClearGig",
    category: "Contract Estimation & FinOps Modeling",
    description: "A contractor estimation tool and illustrative FinOps modeling platform for software engineering proposals and project scoping.",
    subDescription: [
      "Features a 5-step guided estimate creation wizard with step-by-step validation, client record reuse, and partial-save draft recovery.",
      "Calculates one-time milestone costs, recurring items, and adjustable contingency buffers and profit margins.",
      "Includes an interactive FinOps audit projection view modeling assumed cloud-spend savings and projected contractor fees.",
      "Provides a public price-free showcase (/showcase) displaying scope calculation methodology without exposing currency figures."
    ],
    href: "https://clear-gig.vercel.app/showcase",
    source: "https://github.com/BradleyXiX/Cleargig",
    logo: "",
    image: "/assets/projects/cleargig.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "ClearGig showcase screen displaying public headline, scope calculation methodology, and interactive sample scenario cards",
    visibleStack: ["Next.js", "Express", "Prisma ORM", "PostgreSQL", "TypeScript", "TailwindCSS"],
    tags: [
      { id: 1, name: "Next JS", path: "/assets/logos/nextjs-icon.svg" },
      { id: 2, name: "React", path: "/assets/logos/react.svg" },
      { id: 3, name: "TypeScript", path: "/assets/logos/typescript-programming-language-icon.svg" },
      { id: 4, name: "TailwindCSS", path: "/assets/logos/tailwindcss.svg" },
      { id: 5, name: "Express", path: "/assets/logos/express-js-icon.svg" },
      { id: 6, name: "Prisma ORM", path: "/assets/logos/prisma-logo.svg" },
      { id: 7, name: "PostgreSQL", path: "/assets/logos/postgresql-logo" }
    ],
    evidenceRef: "ClearGig/docs/design-v2/evidence/showcase-desktop-1440.png",
  }
];

export const mySocials = [
  {
    name: "WhatsApp",
    href: "https://wa.me/0703966756",
    icon: "/assets/socials/whatsApp.svg",
  },
  {
    name: "Linkedin",
    href: "https://www.linkedin.com/in/bradley-john-chiwo",
    icon: "/assets/socials/linkedIn.svg",
  },
  {
    name: "Instagram",
    href: "https://x.com/Bradley_John11",
    icon: "/assets/socials/x.svg",
  },
];

export const experiences = [
  {
    title: "Software Developer",
    job: "Security & Defense Projects",
    date: "2021-2023",
    contents: [
      "Enhanced application security and developed new features, adhering to standards set by the Passive Defense Organization and National Cyberspace Center.",
      "Designed and implemented intuitive map interfaces using MapsUI, enhancing user experience and enabling seamless interactive map integration.",
      "Developed applications for industrial automation, leveraging C++ and the Fatek API for PLC communication.",
      "Enhanced responsiveness and usability of applications using Windows Forms and WPF frameworks.",
      "Executed XML to SVG conversions using X-DOM, ensuring dynamic and efficient data visualization.",
    ],
  },
  {
    title: "Back-End Developer",
    job: "Car Manufacture",
    date: "2023-2024",
    contents: [
      "Engineered systems for large-scale data ingestion and analysis, ensuring efficient data processing and storage.",
      "Developed back-end systems enabling vehicle-to-cloud communication for telemetry, diagnostics, and remote control:",
      "✅ Implemented secure APIs, following ISO 26262 automotive safety standards.",
      "✅ Ensured data privacy for customers and partners through industry-compliant protocols.",
      "✅ Delivered remote features like over-the-air updates, real-time tracking, and remote start capabilities.",
    ],
  },
  {
    title: "Freelance Developer",
    job: "Self-Employed",
    date: "2025-Present",
    contents: [
      "Created a personal portfolio using Three.js, React, Vite, and WebAPI to showcase technical expertise.",
      "Continuously enhancing technical skills and expanding expertise in modern web development and back-end technologies.",
    ],
  },
];
export const reviews = [
  {
    name: "John",
    username: "@john",
    body: "example",
    img: "example.com",
  },
];
