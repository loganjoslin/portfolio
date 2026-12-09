// Home, about and project pages. Everything here is optional: without it the
// clips show their still poster frames and every link still works.
(() => {
  "use strict";

  // Opened straight from disk (file://), folder links don't resolve to
  // index.html, so point them at it.
  if (location.protocol === "file:") {
    document.querySelectorAll("a[href]").forEach((a) => {
      const href = a.getAttribute("href");
      if (/^[a-z][a-z0-9+.-]*:/i.test(href) || href.startsWith("#")) return;
      const [path, hash] = href.split("#");
      if (path.endsWith("/")) a.setAttribute("href", `${path}index.html${hash ? `#${hash}` : ""}`);
    });
  }

  // Looping clips (home thumbnails and project-page videos): play while on
  // screen. Each clip is cut to loop cleanly. A clip whose first frame
  // differs from its still poster (the A4 clips open on the previous arm)
  // names that frame in data-start-poster, a file beside the poster; it is
  // swapped in only when the clip will play.
  // Visitors who ask for reduced motion see the posters; project-page clips
  // then get native controls so they can still be played on request.
  const videos = [...document.querySelectorAll("video[data-thumb]")];
  if (!videos.length) return;
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce || !("IntersectionObserver" in window)) {
    videos.forEach((v) => { if (v.id) v.controls = true; });
    return;
  }
  videos.forEach((v) => {
    if (v.dataset.startPoster) v.poster = new URL(v.dataset.startPoster, v.poster).href;
  });

  const visible = new Set();
  const held = new Set(); // clips the visitor paused

  const start = (v) => {
    if (held.has(v)) return;
    if (v.preload !== "auto") v.preload = "auto";
    v.play().catch(() => {});
  };

  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      const v = e.target;
      if (e.isIntersecting) { visible.add(v); start(v); }
      else { visible.delete(v); v.pause(); }
    });
  }, { threshold: 0.2 });
  videos.forEach((v) => io.observe(v));

  // Pause buttons: data-video names one clip; without it the button covers all.
  const toggles = [...document.querySelectorAll(".motion-toggle")].map((btn) => {
    const one = btn.dataset.video;
    return {
      btn,
      clips: one ? videos.filter((v) => v.id === one) : videos,
      words: one ? ["Pause video", "Play video"] : ["Pause animations", "Play animations"],
    };
  }).filter((t) => t.clips.length);

  const sync = () => toggles.forEach((t) => {
    const paused = t.clips.every((v) => held.has(v));
    t.btn.textContent = paused ? t.words[1] : t.words[0];
    t.btn.dataset.state = paused ? "paused" : "playing"; // icon only; the words carry the meaning
  });

  toggles.forEach((t) => {
    t.btn.hidden = false;
    t.btn.addEventListener("click", () => {
      const pause = !t.clips.every((v) => held.has(v));
      t.clips.forEach((v) => {
        if (pause) { held.add(v); v.pause(); }
        else { held.delete(v); if (visible.has(v)) start(v); }
      });
      sync();
    });
  });
})();
