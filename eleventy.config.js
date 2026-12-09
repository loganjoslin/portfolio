// Eleventy configuration for Logan Joslin's engineering portfolio.
// Build: npm run build   ->  writes the finished site to _site/
// Preview while editing: npm start  ->  http://localhost:8080

import path from "node:path";
import fs from "node:fs";
import crypto from "node:crypto";
import katex from "katex";
import { eleventyImageTransformPlugin } from "@11ty/eleventy-img";

export default function (eleventyConfig) {
  // ---- Files copied as-is -------------------------------------------------
  eleventyConfig.addPassthroughCopy({ "src/assets": "assets" });
  eleventyConfig.addPassthroughCopy({ "src/media/video": "media/video" });
  eleventyConfig.addPassthroughCopy({ "src/media/files": "media/files" });
  eleventyConfig.addPassthroughCopy({ "src/favicon.svg": "favicon.svg" });
  eleventyConfig.addPassthroughCopy({ "src/favicon-l.svg": "favicon-l.svg" });
  eleventyConfig.addPassthroughCopy({ "src/favicon-32.png": "favicon-32.png" });
  eleventyConfig.addPassthroughCopy({ "src/apple-touch-icon.png": "apple-touch-icon.png" });
  eleventyConfig.addPassthroughCopy({ "src/robots.txt": "robots.txt" });

  // Rebuild when charts or CSS/JS change during `npm start`
  eleventyConfig.addWatchTarget("src/assets/");
  eleventyConfig.addWatchTarget("src/_includes/charts/");

  // ---- Images -------------------------------------------------------------
  // Any <img src="/media/..."> in a page is converted at build time into a
  // responsive WebP set with width/height attributes. Put large, good-quality
  // originals in src/media/ and reference them by path; nothing else to do.
  eleventyConfig.addPlugin(eleventyImageTransformPlugin, {
    formats: ["webp"],
    widths: [480, 960, 1600, 2400],
    urlPath: "/img/",
    outputDir: "_site/img/",
    sharpWebpOptions: { quality: 80 },
    htmlOptions: {
      imgAttributes: {
        loading: "lazy",
        decoding: "async",
        sizes: "(min-width: 1100px) 760px, 100vw",
      },
    },
  });

  // ---- Relative URLs --------------------------------------------------------
  // Templates use root-relative paths ("/work/..."). This rewrites them as
  // page-relative paths so the built site works at any address, including a
  // GitHub Pages project folder such as username.github.io/portfolio/.
  // Videos, the résumé, CSS and JS keep their file names when they are re-made, so each
  // link also carries a short fingerprint of the file's contents (?v=...).
  // A browser then fetches the new file instead of showing a cached copy.
  const fingerprints = new Map();
  const fingerprint = (target) => {
    if (!/^\/(media\/(video|files)|assets)\//.test(target)) return "";
    const file = path.join("src", target);
    try {
      const stat = fs.statSync(file);
      const key = `${file}:${stat.mtimeMs}:${stat.size}`;
      if (!fingerprints.has(key)) {
        fingerprints.set(key, crypto.createHash("md5").update(fs.readFileSync(file)).digest("hex").slice(0, 8));
      }
      return "?v=" + fingerprints.get(key);
    } catch {
      return "";
    }
  };
  eleventyConfig.htmlTransformer.addUrlTransform(
    "html",
    function (url) {
      if (typeof url !== "string" || !url.startsWith("/") || url.startsWith("//")) return url;
      const pageUrl = this.url || "/";
      const fromDir = pageUrl.endsWith("/") ? pageUrl : pageUrl.slice(0, pageUrl.lastIndexOf("/") + 1);
      const [target, hash = ""] = url.split("#");
      let rel = path.posix.relative(fromDir, target || "/");
      if ((target.endsWith("/") || target === "") && rel !== "" && !rel.endsWith("/")) rel += "/";
      if (rel === "") rel = "./";
      return rel + fingerprint(target) + (hash ? "#" + hash : "");
    },
    { priority: -3 }
  );

  // ---- Math (rendered to HTML at build time, no JavaScript needed) ---------
  const renderMath = (tex, display) =>
    katex.renderToString(String(tex).trim(), { displayMode: display, throwOnError: false, strict: "ignore" });
  eleventyConfig.addShortcode("m", (tex) => renderMath(tex, false));
  eleventyConfig.addPairedShortcode("eq", (tex) => `<div class="eq">${renderMath(tex, true)}</div>`);

  // ---- Filters ------------------------------------------------------------
  eleventyConfig.addFilter("byOrder", (items) =>
    [...items].sort((a, b) => (a.data.order ?? 99) - (b.data.order ?? 99))
  );
  eleventyConfig.addFilter("json", (value) => JSON.stringify(value));

  // Constant-torque cam: SVG path of the profile (y flipped for screen) and
  // the model state at a given cam angle. Data comes from src/_data/cam.json.
  eleventyConfig.addFilter("camPath", (pts, n) => {
    const use = n ? pts.slice(0, n) : pts;
    return "M" + use.map((p) => `${p[0].toFixed(2)},${(-p[1]).toFixed(2)}`).join(" L") + (n ? "" : " Z");
  });
  eleventyConfig.addFilter("camState", (cam, deg) => {
    const LBF = 4.4482216152605, IN = 25.4;
    const { a_lbf: a, b_lbf_in: b, K_lbf_in: K } = cam;
    const th = (deg * Math.PI) / 180;
    const q = (Math.sqrt(a * a + 2 * b * K * th) - a) / b;
    const F = (a + b * q) * LBF;
    const arm = (K / (a + b * q)) * IN;
    const xc = cam.roller_x0 + q * IN;
    const fx = xc + cam.roller_r - 4; // follower block, 26 mm long
    const x1 = fx + 26, x2 = 170, n = 10, amp = 7, seg = (x2 - x1) / (n + 1);
    let spring = `M${x1.toFixed(2)},0 L${(x1 + seg / 2).toFixed(2)},0`;
    for (let i = 0; i < n; i++) spring += ` L${(x1 + seg / 2 + seg * (i + 0.5)).toFixed(2)},${i % 2 ? amp : -amp}`;
    spring += ` L${(x2 - seg / 2).toFixed(2)},0 L${x2.toFixed(2)},0`;
    return {
      q, xc: xc.toFixed(2), fx: fx.toFixed(2), spring,
      F: Math.round(F), arm: arm.toFixed(1), T: ((F * arm) / 1000).toFixed(2),
    };
  });
  eleventyConfig.addFilter("neighbors", (items, url) => {
    const i = items.findIndex((p) => p.url === url);
    return { prev: i > 0 ? items[i - 1] : null, next: i >= 0 && i < items.length - 1 ? items[i + 1] : null };
  });

  // ---- Collections ----------------------------------------------------------
  eleventyConfig.addCollection("projects", (api) =>
    api
      .getFilteredByGlob("src/work/*.njk")
      .filter((p) => !p.data.draft)
      .sort((a, b) => (a.data.order ?? 99) - (b.data.order ?? 99))
  );

  return {
    dir: { input: "src", output: "_site", includes: "_includes", data: "_data" },
    templateFormats: ["njk", "md", "html"],
    htmlTemplateEngine: "njk",
    markdownTemplateEngine: "njk",
  };
}
