import './App.css';

// ---------------------------------------------------------------
// EDIT YOUR CONTENT HERE. Nothing below this file needs touching
// unless you want to change layout/styling (see App.css for that).
// ---------------------------------------------------------------

const NAME = "Yejin Kong";

const BIO = `
  I'm a fourth-year student at the University of Toronto studying Genome Biology and Sociology. 
  I started as a pre-med aiming to become an ophthalmologist because of how granular and detailed our eyes are. As I saw how quickly AI was developing, I had 
  the opportunity to join a medtech startup. Right now I'm at Corvita Biomedical building a voice dictation tool for neonatal nurses,
  training speech models so they can chart accurately without stepping away from care.
`;

const LINKS = [
  { label: "email", href: "mailto:ykong0418@gmail.com" },
  { label: "github", href: "https://github.com/yjkong04" },
  { label: "linkedin", href: "https://linkedin.com/in/yejin-kong" },
];

const SECTIONS = [
  {
    title: "now",
    items: [
      "Applied ML Scientist at Corvita Biomedical. I was the second hire after the co-founders. I started with no regulatory experience and went on to lead formal submissions to Health Canada and the FDA. I taught myself ML engineering basics and built a CNN that helped speed up our data acquisition and processing 3x.",
    ],
  },
];

// Project cards. Each card: title, one short summary line, a screenshot, and links.
// To swap a screenshot, replace the file in public/projects/ (keep the same name),
// or point "image" at a new file there. Screenshots look best at 16:10.
const PROJECTS = [
  {
    title: "Central Dogma",
    summary: "Ask a biology question and get an answer from full-text PubMed Central papers, with every claim linked to the passage or figure behind it.",
    image: "/projects/central-dogma.jpg",
    links: [
      { label: "demo", href: "https://d3kt4p4m7xhc46.cloudfront.net" },
      { label: "repo", href: "https://github.com/yjkong04/central-dogma" },
    ],
  },
  {
    title: "Neonatal Jaundice Classifier",
    summary: "ResNet50 trained on public photos of adult skin lesions, as a stand-in for scarce neonatal jaundice images. Calibrated, and runs entirely in your browser.",
    image: "/projects/jaundice-classifier.jpg",
    links: [
      { label: "demo", href: "https://huggingface.co/spaces/yjkong04/neonatal-jaundice-severity-classifier" },
      { label: "repo", href: "https://github.com/yjkong04/neonatal-ml-learning" },
    ],
  },
  {
    title: "Storypipe",
    summary: "Turns hours of GTA 6 gameplay into short vertical videos by picking the few seconds a stranger will watch. 30,000+ YouTube views in its first month.",
    image: "/projects/storypipe.jpg",
    links: [
      { label: "demo", href: "/storypipe/" },
      { label: "repo", href: "https://github.com/jlee31/content-pipeline" },
    ],
  },
  {
    title: "Stockdesk",
    summary: "Every night, Claude reviews a stock watchlist and proposes paper trades with cited sources. I approve or reject each one, and both of us are scored against the S&P 500.",
    image: "/projects/stock-desk.jpg",
    links: [
      { label: "repo", href: "https://github.com/yjkong04/stock-desk" },
    ],
  },
];

// ---------------------------------------------------------------
// Layout. You shouldn't need to touch anything below this line.
// ---------------------------------------------------------------

function ProjectLinks({ links, project }) {
  return (
    <span className="item-links">
      (
      {links.map((link, j) => (
        <span key={link.label}>
          <a href={link.href} target="_blank" rel="noopener noreferrer">
            {link.label}
            <span className="sr-only"> for {project}</span>
          </a>
          {j < links.length - 1 ? " · " : ""}
        </span>
      ))}
      )
    </span>
  );
}

function App() {
  return (
    <main className="page">
      <header className="header">
        <div className="intro">
          <h1>{NAME}</h1>
          <p className="bio">{BIO}</p>
          <p className="links">
            {LINKS.map((link, i) => (
              <span key={link.label}>
                <a href={link.href}>{link.label}</a>
                {i < LINKS.length - 1 ? " / " : ""}
              </span>
            ))}
          </p>
        </div>
      </header>

      {SECTIONS.map((section) => (
        <section className="section" key={section.title}>
          <h2>{section.title}</h2>
          <ul>
            {section.items.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </section>
      ))}

      <section className="section">
        <h2>projects</h2>
        <div className="project-grid">
          {PROJECTS.map((project) => (
            <article className="project-card" key={project.title}>
              <a
                className="project-thumb"
                href={(project.links.find((l) => l.label === "demo") || project.links[0]).href}
                target="_blank"
                rel="noopener noreferrer"
                tabIndex={-1}
                aria-hidden="true"
              >
                <img src={project.image} alt="" width="1280" height="800" />
              </a>
              <h3 className="project-title">{project.title}</h3>
              <p className="project-summary">{project.summary}</p>
              <p className="project-links">
                <ProjectLinks links={project.links} project={project.title} />
              </p>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}

export default App;
