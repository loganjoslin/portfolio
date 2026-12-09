// Site-wide details. Edit these values; every page picks them up.
import fs from "node:fs";

const resumeFile = "src/media/files/Logan_Joslin_Resume.pdf";

export default {
  name: "Logan Joslin",

  // Look of the site. "editorial": grey-green paper, forest-green accents, serif
  // headings over sans-serif text (src/assets/css/theme-editorial.css).
  // Set to "" to go back to the original warm paper look.
  theme: "editorial",
  title: "Logan Joslin | Mechanical design for robots",
  description:
    "Engineering Physics student at UBC. Robot arm joints, competition mechanisms, motor control and the analysis behind them.",

  // Shown in the hero and the contact section. Update when the term changes.
  program: "Engineering Physics student at the University of British Columbia",
  year: "Third-year",
  availability: "Looking for a summer 2027 co-op in mechanical design, actuators or robotics.",

  email: "ljosli01@student.ubc.ca",
  linkedin: "https://www.linkedin.com/in/loganjoslin",
  github: "https://github.com/loganjoslin",

  // The résumé link appears automatically once the PDF exists at the path below.
  resume: fs.existsSync(resumeFile) ? "/media/files/Logan_Joslin_Resume.pdf" : null,

  // Absolute address of the deployed site, e.g. "https://loganjoslin.github.io".
  // Leave empty until the site is published; it only affects link previews.
  url: "https://loganjoslin.com",

  updated: "December 2026",
};
