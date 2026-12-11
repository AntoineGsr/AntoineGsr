"""
Contenu du README, repris du portfolio (portfolio/client/data/poc.ts), version anglaise.
Source de vérité : le CV 2026. Ne rien ajouter ici qui n'y figure pas.
"""

SITE = "https://www.antoine-gasser.fr/en"
CV = "https://www.antoine-gasser.fr/Antoine_Gasser_CV_2026.pdf"
LINKEDIN = "https://linkedin.com/in/antoine-gasser"
CONTACT = "https://www.antoine-gasser.fr/en#contact"

NAME = "Antoine Gasser"
ROLE = "Full-Stack TypeScript Tech Lead"
PHRASES = [
    "I lead engineering teams.",
    "I design architectures.",
    "I ship SaaS products.",
    "I scope with founders.",
    "I build agentically.",
]
INTRO = (
    "5 years on B2B and B2C SaaS platforms: health, e-learning, legal-tech, AI and Web3. "
    "I own products end to end, from gathering requirements with founders to production, "
    "carrying the architecture, the product vision and team coordination. "
    "Founder of two live SaaS products, OhMyDoug and Launchr."
)
AVAILABILITY = "Open to a Tech Lead role (Full-time · Freelance)"
LOCATION = "Nancy, France · Remote"

KEY_FIGURES = [
    ("5", "years of full-stack experience"),
    ("2", "SaaS products founded, live"),
    ("Top 15", "global Web3 iGaming platform"),
    ("€1M+", "client revenue in 10 months"),
    ("1,800+", "projects managed in one CRM"),
]

# Bandeau « What I've built » : (id, nom, type, accroche)
BUILT = [
    ("cliqlist", "CLIQLIST", "MISSION", "Full-Stack Tech Lead · leads developers · BE / LU / FR"),
    ("launchr", "Launchr", "FOUNDER", "A full website deployed from a one-sentence brief"),
    ("vkstudio", "VKSTUDIO", "MISSION", "€1M+ client revenue in 10 months"),
    ("ohmydoug", "OhMyDoug", "FOUNDER", "B2B2C marketplace · France, Switzerland, Belgium"),
    ("reforestaction", "Reforest'Action", "MISSION", "1,800+ project CRM · 3,000+ partners"),
    ("tiime", "Tiime", "INTERNSHIP", "Company creation & capital deposit"),
]

PRODUCTS = [
    {
        "id": "launchr",
        "name": "Launchr",
        "period": "May 2026",
        "url": "https://launchr.fr",
        "host": "launchr.fr",
        "metric": "A full website deployed from a one-sentence brief",
        "tagline": "No-code website builder for solopreneurs and tradespeople, with AI-generated content, local SEO and automatic deployment.",
        "stack": ["Next.js", "TypeScript", "MongoDB", "Claude API"],
    },
    {
        "id": "ohmydoug",
        "name": "OhMyDoug",
        "period": "Mar 2026",
        "url": "https://ohmydoug.com",
        "host": "ohmydoug.com",
        "metric": "Built and launched solo, from Figma to go-to-market",
        "tagline": "B2B2C SaaS marketplace connecting dog owners with canine professionals in France, Switzerland and Belgium.",
        "stack": ["Next.js", "TypeScript", "MongoDB", "Stripe"],
    },
]

# Expériences : (période, entreprise, contrat, en poste, rôle, accroche, stack)
EXPERIENCE = [
    ("Mar 2025 – present", "CLIQLIST", "FREELANCE", True, "Full-Stack Tech Lead",
     "Technical lead · leads developers · Claude API · BE / LU / FR", ["Next.js", "Node.js", "Claude API"]),
    ("Dec 2024 – Sep 2025", "VKSTUDIO", "FREELANCE", False, "Full-Stack Tech Lead",
     "€1M+ client revenue in 10 months · 3,800+ new users", ["Next.js", "Node.js", "MongoDB"]),
    ("May 2024 – Apr 2025", "Space Gaming BV", "FREELANCE", False, "Full-Stack Developer, Node.js / React",
     "Top-15 global Web3 iGaming platform", ["Node.js", "React", "AWS"]),
    ("Apr – Oct 2024", "Voxti", "FREELANCE", False, "Full-Stack Developer, TypeScript / AI",
     "AI transcription · Meet, Teams, Zoom", ["TypeScript", "Speech-to-text", "NLP"]),
    ("Mar 2023 – Jun 2024", "Reforest'Action", "FREELANCE", False, "Full-Stack Developer, Node.js / PostgreSQL",
     "1,800+ project CRM · 3,000+ partners", ["Node.js", "PostgreSQL", "Prisma"]),
    ("Nov 2023 – May 2024", "Lefebvre Dalloz", "FREELANCE", False, "Full-Stack Developer, TypeScript / React",
     "V2 delivery · TypeScript migration", ["React", "tRPC", "Zod"]),
]
EARLIER = "Earlier · Tiime (front-end internship, 2023) · PwC Luxembourg (front-end internship, 2021)"

METHOD_INTRO = (
    "I have been building in agentic mode (Claude Code) on all my projects for over a year, "
    "and I bring it into engineering teams. My time goes into scoping and specifications; "
    "the AI writes the code inside a proven process that guarantees its quality."
)
METHOD = [
    ("Specs first", "Specifications are validated before any implementation (SDD)."),
    ("Tests up front", "Tests are written before the code (TDD)."),
    ("Architecture enforced", "Architecture rules are checked automatically."),
    ("Functional acceptance", "Every feature goes through acceptance testing before release."),
]
METHOD_OUTRO = "Every AI action is logged, and every technical and product decision is mine."

# Ressources qui exposent la méthode (portfolio, METHOD.resources) : une carte cliquable chacune.
METHOD_RESOURCES = [
    {
        "id": "sopra-steria",
        "kind": "Talk · video",
        "title": "Vibe coding : la méthode de Sopra Steria",
        "source": "IA Pau",
        "url": "https://www.youtube.com/watch?v=ZLALgPO1N0w",
        "why": "The AI workflow closest to my own.",
    },
    {
        "id": "boring-architecture",
        "kind": "Talk · video",
        "title": "The Boring Architecture",
        "source": "Michel Domenjoud & Nicolas de Nayer · LaDuckConf",
        "url": "https://www.youtube.com/watch?v=msnQbIQFsw4",
        "why": "How I see software design: simple, proven choices.",
    },
    {
        "id": "unhobbling",
        "kind": "Article",
        "title": "Unhobbling agent harnesses",
        "source": "Lance Martin · claude.dev",
        "url": "https://claude.dev/blog/unhobbling-agent-harnesses/",
        "why": "The principle behind my skills: give the agent structure without hobbling it.",
    },
]

SKILLS = [
    ("Product & project", ["Product discovery", "Product management", "Team management", "Requirements gathering",
                           "Scoping", "Roadmapping", "MVP delivery", "Agile / Scrum", "UI/UX", "Figma"]),
    ("Front-end", ["React", "Next.js", "TypeScript", "Tailwind CSS", "shadcn/ui"]),
    ("Back-end", ["Node.js", "NestJS", "TypeScript"]),
    ("Data & AI", ["AI integration", "Prompt engineering", "n8n", "Agents & Workflows", "Agentic development"]),
    ("Infrastructure", ["PostgreSQL", "MongoDB", "Docker", "Traefik", "Kubernetes", "CI/CD", "Hetzner", "Monitoring"]),
    ("Growth & SEO", ["Technical SEO", "PostHog", "Core Web Vitals", "GA4", "Search Console"]),
]
LANGUAGES = ["French · native", "English · B2, professional working"]
EDUCATION = "Epitech · Master in Information Technology (GPA 3.42) · double degree TU Dublin, CPD in Data Analytics"

CONTACT_TITLE = "Let’s talk about your team or your project."
CONTACT_LEAD = "Through the contact form on my website, by email or on LinkedIn."
