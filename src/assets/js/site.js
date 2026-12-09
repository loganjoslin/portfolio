// Small, dependency-free behaviours. Everything here enhances content that
// already works without JavaScript.
(() => {
  "use strict";
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* --------------------------------------------- opened straight from disk */
  // Pages link to folders ("work/x/"). A web server serves their index.html;
  // a file:// URL does not, so point those links at index.html directly.
  if (location.protocol === "file:") {
    document.querySelectorAll("a[href]").forEach((a) => {
      const href = a.getAttribute("href");
      if (/^[a-z][a-z0-9+.-]*:/i.test(href) || href.startsWith("#")) return;
      const [path, hash] = href.split("#");
      if (path.endsWith("/")) a.setAttribute("href", `${path}index.html${hash ? `#${hash}` : ""}`);
    });
  }

  /* ---------------------------------------------------------------- hero */
  document.querySelectorAll("[data-hero-video]").forEach((fig) => {
    const video = fig.querySelector("video");
    const btn = fig.querySelector(".pause-btn");
    if (!video || !btn) return;
    const saveData = navigator.connection && navigator.connection.saveData;
    if (reduceMotion || saveData) {
      video.removeAttribute("autoplay");
      video.pause();
      if (saveData) { fig.classList.add("still"); }
      return;
    }
    const setLabel = () => { btn.textContent = video.paused ? "Play animation" : "Pause animation"; };
    btn.addEventListener("click", () => { video.paused ? video.play() : video.pause(); setLabel(); });
    video.addEventListener("play", setLabel);
    video.addEventListener("pause", setLabel);
    const p = video.play();
    if (p && p.catch) p.catch(() => setLabel());
    setLabel();
  });

  /* ------------------------------------------------- exploded-view player */
  document.querySelectorAll("figure.player").forEach((fig) => {
    fig.classList.remove("no-js");
    const video = fig.querySelector("video");
    const play = fig.querySelector(".play");
    const scrub = fig.querySelector(".scrub");
    const chapterBtns = [...fig.querySelectorAll(".chapters button")];
    const duration = parseFloat(fig.dataset.duration) || 0;
    let loaded = false;
    let scrubbing = false;

    const ensureLoaded = () => {
      if (loaded) return;
      loaded = true;
      video.preload = "auto";
      video.load();
    };
    const dur = () => (isFinite(video.duration) && video.duration > 0 ? video.duration : duration);
    const markChapter = (t) => {
      let active = -1;
      chapterBtns.forEach((b, i) => { if (t >= parseFloat(b.dataset.t) - 0.05) active = i; });
      chapterBtns.forEach((b, i) => b.setAttribute("aria-pressed", String(i === active)));
    };
    const seek = (t) => {
      ensureLoaded();
      const go = () => { video.currentTime = Math.min(Math.max(t, 0), dur() - 0.05); };
      if (video.readyState >= 1) go(); else video.addEventListener("loadedmetadata", go, { once: true });
    };
    const label = () => { play.textContent = video.paused ? (video.ended ? "Replay" : "Play") : "Pause"; };

    play.addEventListener("click", () => {
      ensureLoaded();
      if (video.paused) {
        if (video.ended || (scrub.value === "1000" && video.currentTime === 0)) seek(0);
        video.play();
      } else video.pause();
    });
    video.addEventListener("play", label);
    video.addEventListener("pause", label);
    video.addEventListener("ended", label);
    video.addEventListener("timeupdate", () => {
      if (scrubbing) return;
      const d = dur();
      if (d) scrub.value = String(Math.round((video.currentTime / d) * 1000));
      markChapter(video.currentTime);
    });
    scrub.addEventListener("input", () => {
      scrubbing = true;
      video.pause();
      const t = (parseInt(scrub.value, 10) / 1000) * dur();
      seek(t);
      markChapter(t);
    });
    scrub.addEventListener("change", () => { scrubbing = false; });
    chapterBtns.forEach((b) => b.addEventListener("click", () => {
      const t = parseFloat(b.dataset.t);
      seek(t);
      const d = dur();
      if (d) scrub.value = String(Math.round((t / d) * 1000));
      markChapter(t);
      video.play();
    }));
    markChapter(dur());
    label();
  });

  /* -------------------------------------------------- callout figures */
  document.querySelectorAll("[data-callouts]").forEach((fig) => {
    const groups = [...fig.querySelectorAll(".leaders g[data-key]")];
    const keys = [...fig.querySelectorAll(".keys li[data-key]")];
    const set = (k) => {
      groups.forEach((g) => g.classList.toggle("is-active", g.dataset.key === k));
      keys.forEach((li) => li.classList.toggle("is-active", li.dataset.key === k));
    };
    keys.forEach((li) => {
      li.tabIndex = 0;
      li.addEventListener("mouseenter", () => set(li.dataset.key));
      li.addEventListener("focus", () => set(li.dataset.key));
      li.addEventListener("click", () => set(li.dataset.key));
      li.addEventListener("mouseleave", () => set(null));
      li.addEventListener("blur", () => set(null));
    });
  });

  /* ----------------------------------------------------------- lightbox */
  const largest = (img) => {
    const set = img.getAttribute("srcset");
    if (!set) return img.currentSrc || img.src;
    let best = null, bestW = 0;
    set.split(",").forEach((part) => {
      const [url, w] = part.trim().split(/\s+/);
      const n = parseInt(w, 10) || 0;
      if (n >= bestW) { bestW = n; best = url; }
    });
    return best ? new URL(best, img.baseURI).href : img.src;
  };
  let dialog = null;
  const openLightbox = (img) => {
    if (!dialog) {
      dialog = document.createElement("dialog");
      dialog.className = "lightbox";
      dialog.innerHTML = '<img alt=""><div class="lb-bar"><span class="lb-cap"></span><button type="button">Close</button></div>';
      document.body.appendChild(dialog);
      dialog.querySelector("button").addEventListener("click", () => dialog.close());
      dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
    }
    const big = dialog.querySelector("img");
    big.src = largest(img);
    big.alt = img.alt;
    const cap = img.closest("figure")?.querySelector(".cap");
    dialog.querySelector(".lb-cap").textContent = cap ? cap.textContent : "";
    dialog.showModal();
  };
  document.querySelectorAll("img[data-zoom]").forEach((img) => {
    img.tabIndex = 0;
    img.setAttribute("role", "button");
    img.setAttribute("aria-label", `Enlarge image: ${img.alt}`);
    img.addEventListener("click", () => openLightbox(img));
    img.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openLightbox(img); } });
  });

  /* --------------------------------------------- "on this page" highlight */
  // The current section is the last one whose top has passed 35% of the viewport.
  const railLinks = [...document.querySelectorAll(".rail a[href^='#']")];
  if (railLinks.length) {
    const sections = railLinks
      .map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1))))
      .filter(Boolean);
    let queued = false;
    const update = () => {
      queued = false;
      const line = window.innerHeight * 0.35;
      let current = null;
      sections.forEach((sec) => { if (sec.getBoundingClientRect().top <= line) current = sec.id; });
      railLinks.forEach((a) => {
        const on = a.hash.slice(1) === current;
        a.classList.toggle("is-current", on);
        if (on) a.setAttribute("aria-current", "location"); else a.removeAttribute("aria-current");
      });
    };
    window.addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(update); } }, { passive: true });
    window.addEventListener("resize", update);
    update();
  }

  /* ------------------------------------------------------ chart tooltips */
  document.querySelectorAll("[data-chart]").forEach((fig) => {
    const svg = fig.querySelector("svg");
    if (!svg) return;
    const tip = document.createElement("div");
    tip.className = "tooltip";
    tip.hidden = true;
    tip.setAttribute("role", "status");
    fig.appendChild(tip);
    const show = (el) => {
      const r = el.getBoundingClientRect();
      const f = fig.getBoundingClientRect();
      tip.textContent = el.dataset.tip;
      tip.hidden = false;
      const x = Math.min(Math.max(r.left + r.width / 2 - f.left, 90), f.width - 90);
      tip.style.left = `${x}px`;
      tip.style.top = `${Math.max(r.top - f.top, 24)}px`;
    };
    const hide = () => { tip.hidden = true; };
    svg.querySelectorAll("[data-tip]").forEach((el) => {
      el.addEventListener("mouseenter", () => show(el));
      el.addEventListener("mouseleave", hide);
      el.addEventListener("focus", () => show(el));
      el.addEventListener("blur", hide);
    });
  });

  /* ---------------------------------------------- interactive cam figure */
  // The cam outline, roller and spring are drawn at build time (theta = 0).
  // This only rotates the cam, slides the follower and updates the readouts.
  document.querySelectorAll("[data-cam]").forEach((camFig) => {
    const data = JSON.parse(camFig.querySelector("script[type='application/json']").textContent);
    const svg = camFig.querySelector("svg");
    const camG = svg.querySelector(".cam-rot");
    const roller = svg.querySelector(".roller");
    const follower = svg.querySelector(".follower");
    const spring = svg.querySelector(".spring");
    const slider = camFig.querySelector("input[type=range]");
    const playBtn = camFig.querySelector("[data-play]");
    const out = {
      angle: camFig.querySelector("[data-out=angle]"),
      force: camFig.querySelector("[data-out=force]"),
      arm: camFig.querySelector("[data-out=arm]"),
      torque: camFig.querySelector("[data-out=torque]"),
    };
    const LBF = 4.4482216152605, IN = 25.4;
    const { a_lbf: a, b_lbf_in: b, K_lbf_in: K, stroke_deg: M, roller_r: R, roller_x0: x0 } = data;
    const wallX = parseFloat(spring.dataset.wall);
    const q = (th) => (Math.sqrt(a * a + 2 * b * K * th) - a) / b; // inches

    const springPath = (x1, x2) => {
      const n = 10, amp = 7, seg = (x2 - x1) / (n + 1);
      let d = `M${x1.toFixed(2)},0 L${(x1 + seg / 2).toFixed(2)},0`;
      for (let i = 0; i < n; i++) d += ` L${(x1 + seg / 2 + seg * (i + 0.5)).toFixed(2)},${i % 2 ? amp : -amp}`;
      return d + ` L${(x2 - seg / 2).toFixed(2)},0 L${x2.toFixed(2)},0`;
    };

    const render = (deg) => {
      const qi = q((deg * Math.PI) / 180);
      const xc = x0 + qi * IN; // roller centre, mm
      camG.setAttribute("transform", `rotate(${deg.toFixed(2)})`); // screen-clockwise
      roller.setAttribute("cx", xc.toFixed(2));
      const fx = xc + R - 4;
      follower.setAttribute("x", fx.toFixed(2));
      spring.setAttribute("d", springPath(fx + 26, wallX));
      const F = (a + b * qi) * LBF;
      const arm = (K / (a + b * qi)) * IN;
      const T = (F * arm) / 1000;
      out.angle.textContent = `${Math.round(deg)}°`;
      out.force.textContent = `${Math.round(F)} N`;
      out.arm.textContent = `${arm.toFixed(1)} mm`;
      out.torque.textContent = `${T.toFixed(2)} N·m`;
      slider.setAttribute("aria-valuetext",
        `${Math.round(deg)} degrees: spring force ${Math.round(F)} newtons, lever arm ${arm.toFixed(1)} millimetres, torque ${T.toFixed(2)} newton metres`);
    };

    let raf = null;
    const stop = () => {
      if (raf) cancelAnimationFrame(raf);
      raf = null;
      playBtn.textContent = "Run the stroke";
    };
    slider.addEventListener("input", () => { stop(); render(parseFloat(slider.value)); });
    playBtn.addEventListener("click", () => {
      if (raf) { stop(); return; }
      playBtn.textContent = "Stop";
      const startDeg = parseFloat(slider.value) >= M ? 0 : parseFloat(slider.value);
      const t0 = performance.now() - (startDeg / M) * 3500;
      const step = (now) => {
        const u = ((now - t0) / 3500) % 2; // 3.5 s out, 3.5 s back
        const deg = (u < 1 ? u : 2 - u) * M;
        slider.value = String(deg);
        render(deg);
        raf = requestAnimationFrame(step);
      };
      raf = requestAnimationFrame(step);
    });
    camFig.classList.add("is-live");
    render(parseFloat(slider.value));
  });
})();
