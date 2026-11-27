export const myProjects = [
  {
    id: 1,
    title: "InsightScraper (SaaS Foundry)",
    category: "Full-Stack B2B SaaS & Data Mining",
    description: "A production-grade, multi-tenant B2B lead generation platform automating search, scraping, and export workflows.",
    subDescription: [
      "Engineered a production-ready, serverless SaaS architecture that discovers, scrapes, and enriches local business leads across geographic targets.",
      "Implemented strict data isolation using PostgreSQL Row-Level Security (RLS) and Clerk organization tenancy controls.",
      "Integrated automated billing and subscription lifecycle management via Stripe webhooks to enforce plan limits and grace periods.",
      "Deployed containerized serverless tasks on AWS Lambda with concurrency limits to safeguard target domain stability."
    ],
    href: "https://insight-scraper.vercel.app/",
    source: "https://github.com/BradleyXiX/Insight-Scraper",
    logo: "",
    image: "/assets/projects/insight-scraper.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "InsightScraper SaaS dashboard showing verified local business lead discovery and export pipeline",
    visibleStack: ["Next.js", "FastAPI", "PostgreSQL", "AWS Lambda", "Playwright", "Clerk", "Stripe"],
    tags: [
      { id: 1, name: "Next JS", path: "/assets/logos/nextjs-icon.svg" },
      { id: 2, name: "FastAPI", path: "/assets/logos/fastapi-logo.svg" },
      { id: 3, name: "PostgreSQL", path: "/assets/logos/postgresql-logo" },
      { id: 4, name: "AWS Lambda", path: "/assets/logos/AWS-lambda-logo.svg" },
      { id: 5, name: "Playwright", path: "/assets/logos/playwright-logo.svg" },
      { id: 6, name: "Clerk", path: "/assets/logos/clerk-logo.svg" },
      { id: 7, name: "Stripe", path: "/assets/logos/stripe.svg" }
    ],
    evidenceRef: "Insight-Scraper/docs/assets/demo-desktop.png",
  },
  {
    id: 2,
    title: "SupportGenius AI",
    category: "AI Operator Desk & Document Intelligence",
    description: "A stateless customer support console combining vector retrieval, structured prompt assembly, and operator Q&A.",
    subDescription: [
      "Architected a Node.js and Express 5 backend serving an interactive Signal Desk interface for verified business knowledge retrieval.",
      "Implemented document-grounded Retrieval-Augmented Generation (RAG) using cosine similarity over local vector embeddings to synthesize factual responses.",
      "Engineered multi-provider LLM orchestration supporting OpenAI, Google Gemini, and local Ollama model endpoints with model-specific prompts.",
      "Designed operator workflow controls including session context resets, temperature adjustments, and latency tracking without autonomous mutations."
    ],
    href: "https://supportgenius-ai.onrender.com/",
    source: "https://github.com/BradleyXiX/supportgeniusai",
    logo: "",
    image: "/assets/projects/supportgenius-ai.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "SupportGenius AI Signal Desk console showing operator Q&A workflow with document grounding",
    visibleStack: ["Node.js", "Express", "Vector Embeddings", "OpenAI API", "Gemini API", "JavaScript"],
    tags: [
      { id: 1, name: "NodeJS", path: "/assets/logos/node-js-icon.svg" },
      { id: 2, name: "Express", path: "/assets/logos/express-js-icon.svg" },
      { id: 3, name: "LLM APIs", path: "/assets/logos/chatgpt-logo.svg" },
      { id: 4, name: "Vector Databases", path: "/assets/logos/db-logo.svg" }
    ],
    evidenceRef: "SupportGeniusAI/docs/design-v3/screenshots/console-answered-1440.png",
  },
  {
    id: 3,
    title: "Showtime",
    category: "Full-Stack Entertainment Ticketing",
    description: "A full-stack movie discovery and seat reservation platform with authenticated checkout and real-time inventory management.",
    subDescription: [
      "Built a full-stack booking system featuring interactive seat selection grids, movie schedule exploration, and customer order management.",
      "Designed an administrative management portal for screening schedules, hall tier capacity, and live booking volume oversight.",
      "Engineered MongoDB transactional aggregation pipelines to prevent double-booking of seats during concurrent checkouts.",
      "Integrated responsive client state handling with React, Express REST APIs, and automated booking confirmation generation."
    ],
    href: "https://showtime-client-navy.vercel.app/",
    source: "https://github.com/BradleyXiX/showtime",
    logo: "",
    image: "/assets/projects/showtime.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "Showtime movie reservation interface displaying featured films, active showtimes, and booking portal",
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
    description: "An automated sports statistics aggregator and analytics portal providing multi-league standings and performance metrics.",
    subDescription: [
      "Engineered an automated data collection pipeline using containerized Python scrapers (Playwright and BeautifulSoup) to ingest sports statistics into PostgreSQL.",
      "Built an interactive Next.js (App Router) analytics frontend with sortable tables, multi-metric filtering, and league comparison charts.",
      "Implemented responsive data caching and skeleton loading states to maintain sub-second navigation across dense statistical datasets.",
      "Constructed RESTful API services connecting ingestion storage with client analytical views."
    ],
    href: "https://data-turf.vercel.app/",
    source: "https://github.com/BradleyXiX/dataturf",
    logo: "",
    image: "/assets/projects/dataturf.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "DataTurf sports analytics dashboard displaying multi-league standings, performance metrics, and comparison tables",
    visibleStack: ["Next.js", "React", "TypeScript", "TailwindCSS", "PostgreSQL", "Python", "Docker"],
    tags: [
      { id: 1, name: "Next JS", path: "/assets/logos/nextjs-icon.svg" },
      { id: 2, name: "React", path: "/assets/logos/react.svg" },
      { id: 3, name: "TypeScript", path: "/assets/logos/typescript-programming-language-icon.svg" },
      { id: 4, name: "TailwindCSS", path: "/assets/logos/tailwindcss.svg" },
      { id: 5, name: "PostgreSQL", path: "/assets/logos/postgresql-logo" },
      { id: 6, name: "Python", path: "/assets/logos/python-logo.svg" },
      { id: 7, name: "Docker", path: "/assets/logos/docker-logo.svg" }
    ],
    evidenceRef: "https://data-turf.vercel.app/ (live verified at 1440x1000)",
  },
  {
    id: 5,
    title: "ClearGig",
    category: "Contract Estimation & FinOps Modeling",
    description: "A full-stack software scoping and financial projection application with client recovery and interactive cost estimation.",
    subDescription: [
      "Architected a Next.js 16 App Router and Express 5 estimation platform with Prisma ORM and PostgreSQL persistence.",
      "Engineered a 5-step interactive cost estimate wizard supporting margin controls, contingency buffers, and automated client session recovery.",
      "Developed an exploratory FinOps cloud cost scenario modeling module to project infrastructure margins and hourly engineering rates.",
      "Implemented a public price-free showcase (/showcase) highlighting estimation methodology and transparency."
    ],
    href: "https://clear-gig.vercel.app/showcase",
    source: "https://github.com/BradleyXiX/Cleargig",
    logo: "",
    image: "/assets/projects/cleargig.webp",
    imageDimensions: { width: 1440, height: 900 },
    imageAlt: "ClearGig software estimation showcase displaying project scope calculation, cost breakdown, and methodology",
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
