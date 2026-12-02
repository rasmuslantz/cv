// Keep bookmarks to the former single-page portfolio usable.
if (document.querySelector(".workshop-hero") && location.hash) {
  const section = location.hash.slice(1);
  if (section === "education") location.replace("career.html#education");
  if (section.startsWith("case-")) location.replace("automation.html#" + encodeURIComponent(section));
}

const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
const collection = document.querySelector(".collection");
if (collection) setupSlideshow(collection);

function setupSlideshow(collection) {
  const stage = collection.querySelector(".stage");
  const dock = collection.querySelector(".dock");
  const selectors = Array.from(dock.querySelectorAll("[data-show]"));
  const panels = selectors.map((item) =>
    document.getElementById(item.getAttribute("aria-controls")),
  );
  const controls = collection.querySelector(".slide-controls");
  const playback = controls.querySelector(".playback");
  const position = controls.querySelector(".slide-position");
  const interval = 7000;
  let index = 0;
  let playing = !motion.matches;
  let hovering = false;
  let inView = true;
  let timer;
  let pointerIntent;
  let touchStart;

  collection.setAttribute("aria-roledescription", "carousel");
  dock.setAttribute("role", "tablist");
  selectors.forEach((item, i) => {
    item.id = "choose-" + item.dataset.show;
    item.setAttribute("role", "tab");
    panels[i].setAttribute("role", "tabpanel");
    panels[i].setAttribute("aria-labelledby", item.id);
  });
  controls.hidden = false;

  function schedule() {
    window.clearTimeout(timer);
    playback.dataset.playing = String(playing);
    playback.setAttribute(
      "aria-label",
      playing ? "Pause slideshow" : "Play slideshow",
    );
    playback.title = playback.getAttribute("aria-label");
    stage.setAttribute("aria-live", playing ? "off" : "polite");
    if (playing && !hovering && inView && !document.hidden) {
      timer = window.setTimeout(() => show(index + 1), interval);
    }
  }

  function show(next, manual = false, backward = false) {
    if (manual) playing = false;
    index = (next + panels.length) % panels.length;
    stage.dataset.direction = backward ? "previous" : "next";
    selectors.forEach((item, i) => {
      const current = i === index;
      panels[i].toggleAttribute("inert", !current);
      panels[i].hidden = false;
      item.tabIndex = current ? 0 : -1;
      item.setAttribute("aria-selected", String(current));
      if (current) item.setAttribute("aria-current", "true");
      else item.removeAttribute("aria-current");
    });
    position.textContent = index + 1 + " / " + panels.length;
    schedule();
  }

  controls
    .querySelector(".prev-slide")
    .addEventListener("click", () => show(index - 1, true, true));
  controls
    .querySelector(".next-slide")
    .addEventListener("click", () => show(index + 1, true));
  // Capture the requested action before pointer focus pauses rotation.
  playback.addEventListener("pointerdown", () => {
    pointerIntent = !playing;
  });
  playback.addEventListener("click", (event) => {
    playing =
      event.detail && pointerIntent !== undefined ? pointerIntent : !playing;
    pointerIntent = undefined;
    if (playing) hovering = false;
    schedule();
  });
  selectors.forEach((item, i) => {
    item.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)
        return;
      event.preventDefault();
      show(i, true, i < index);
    });
    item.addEventListener("keydown", (event) => {
      const targets = {
        ArrowLeft: i - 1,
        ArrowRight: i + 1,
        Home: 0,
        End: panels.length - 1,
      };
      if (!(event.key in targets)) return;
      event.preventDefault();
      show(targets[event.key], true, targets[event.key] < i);
      selectors[index].focus();
    });
  });
  collection.addEventListener("focusin", (event) => {
    if (
      !collection.contains(event.relatedTarget) ||
      event.target !== playback
    ) {
      playing = false;
      schedule();
    }
  });
  collection.addEventListener("pointerenter", (event) => {
    if (event.pointerType === "mouse") {
      hovering = true;
      schedule();
    }
  });
  collection.addEventListener("pointerleave", () => {
    hovering = false;
    schedule();
  });
  stage.addEventListener(
    "touchstart",
    (event) => {
      const finger = event.touches[0];
      touchStart =
        event.touches.length === 1 && !event.target.closest("a, button")
          ? { x: finger.clientX, y: finger.clientY }
          : null;
      if (touchStart) window.clearTimeout(timer);
    },
    { passive: true },
  );
  stage.addEventListener(
    "touchend",
    (event) => {
      if (!touchStart) {
        schedule();
        return;
      }
      const finger = event.changedTouches[0];
      const dx = finger.clientX - touchStart.x;
      const dy = finger.clientY - touchStart.y;
      touchStart = null;
      if (Math.abs(dx) >= 50 && Math.abs(dx) > Math.abs(dy) * 1.5)
        show(index + (dx < 0 ? 1 : -1), true, dx > 0);
      else schedule();
    },
    { passive: true },
  );
  stage.addEventListener(
    "touchcancel",
    () => {
      touchStart = null;
      schedule();
    },
    { passive: true },
  );
  motion.addEventListener("change", () => {
    if (motion.matches) playing = false;
    schedule();
  });
  document.addEventListener("visibilitychange", schedule);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      inView = entry.isIntersecting;
      schedule();
    }).observe(stage);
  }
  show(0);
}

const rail = document.querySelector(".gallery-rail");
if (rail) {
  const controls = document.querySelector(".rail-controls");
  const [previous, next] = controls.querySelectorAll("button");
  controls.hidden = false;
  function refreshControls() {
    previous.disabled = rail.scrollLeft <= 2;
    next.disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 3;
  }
  for (const button of controls.querySelectorAll("button")) {
    button.addEventListener("click", () => {
      rail.scrollBy({
        left: Number(button.dataset.rail) * rail.clientWidth * 0.84,
        behavior: motion.matches ? "instant" : "smooth",
      });
    });
  }
  rail.addEventListener("scroll", refreshControls, { passive: true });
  window.addEventListener("resize", refreshControls);
  window.addEventListener("load", refreshControls);
  refreshControls();

  if (typeof HTMLDialogElement !== "undefined") setupViewer(rail);
}

function setupViewer(rail) {
  const links = Array.from(rail.querySelectorAll(".expand"));
  const viewer = document.createElement("dialog");
  viewer.className = "viewer";
  viewer.setAttribute("aria-label", "Screenshot viewer");
  viewer.innerHTML =
    '<div class="viewer-head"><span class="count"></span><button type="button" class="close" aria-label="Close screenshot" autofocus>×</button></div><figure><img alt=""><figcaption aria-live="polite"></figcaption></figure><div class="viewer-foot"><button type="button" class="previous" aria-label="Previous screenshot">←</button><button type="button" class="next" aria-label="Next screenshot">→</button></div>';
  document.body.append(viewer);
  let index = 0;
  let opener = null;
  const image = viewer.querySelector("img");
  function show(n) {
    index = (n + links.length) % links.length;
    const link = links[index];
    image.src = link.href;
    image.alt = link.querySelector("img").alt;
    viewer.querySelector("figcaption").textContent = image.alt;
    viewer.querySelector(".count").textContent =
      index + 1 + " / " + links.length;
  }
  links.forEach((link, i) =>
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)
        return;
      event.preventDefault();
      opener = link;
      show(i);
      viewer.showModal();
    }),
  );
  viewer
    .querySelector(".previous")
    .addEventListener("click", () => show(index - 1));
  viewer
    .querySelector(".next")
    .addEventListener("click", () => show(index + 1));
  viewer
    .querySelector(".close")
    .addEventListener("click", () => viewer.close());
  viewer.addEventListener("close", () =>
    opener?.focus({ preventScroll: true }),
  );
  viewer.addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
    event.preventDefault();
    show(index + (event.key === "ArrowRight" ? 1 : -1));
  });
  let start = null;
  viewer.addEventListener(
    "touchstart",
    (event) => {
      start =
        event.touches.length === 1
          ? [event.touches[0].clientX, event.touches[0].clientY]
          : null;
    },
    { passive: true },
  );
  viewer.addEventListener(
    "touchend",
    (event) => {
      if (!start) return;
      const dx = event.changedTouches[0].clientX - start[0];
      const dy = event.changedTouches[0].clientY - start[1];
      if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.5)
        show(index + (dx < 0 ? 1 : -1));
      start = null;
    },
    { passive: true },
  );
  viewer.addEventListener("click", (event) => {
    if (event.target !== viewer) return;
    const b = viewer.getBoundingClientRect();
    if (
      event.clientX < b.left ||
      event.clientX > b.right ||
      event.clientY < b.top ||
      event.clientY > b.bottom
    )
      viewer.close();
  });
}

const timelineStops = document.querySelectorAll(".timeline-stop");
if (timelineStops.length && "IntersectionObserver" in window && !motion.matches) {
  const timelineObserver = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add("on-screen");
        timelineObserver.unobserve(entry.target);
      }
    }
  }, { threshold: 0.12 });
  timelineStops.forEach((stop) => timelineObserver.observe(stop));
}

const reel = document.querySelector(".app-reel");
if (reel) setupAppReel(reel);

function setupAppReel(reel) {
  const shots = [...reel.querySelectorAll(".reel-shot")];
  const captions = [...reel.querySelectorAll(".reel-caption")];
  const captionRail = reel.querySelector(".reel-captions");
  const controls = reel.querySelector(".reel-controls");
  const playback = reel.querySelector(".reel-play");
  let index = 0;
  let playing = !motion.matches;
  let visible = true;
  let hovering = false;
  let timer;

  function schedule() {
    clearTimeout(timer);
    const label = playing ? "Pause app previews" : "Play app previews";
    playback.setAttribute("aria-label", label);
    playback.title = label;
    playback.dataset.paused = String(!playing);
    captionRail.setAttribute("aria-live", playing ? "off" : "polite");
    if (playing && visible && !hovering && !document.hidden) {
      timer = setTimeout(() => change(1), 6500);
    }
  }

  function change(step, manual = false) {
    if (manual) playing = false;
    index = (index + step + shots.length) % shots.length;
    shots.forEach((shot, i) => {
      shot.hidden = false;
      shot.classList.toggle("is-active", i === index);
      shot.setAttribute("aria-hidden", String(i !== index));
      captions[i].hidden = i !== index;
    });
    schedule();
  }

  controls.hidden = false;
  controls.querySelector(".reel-next").addEventListener("click", () => change(1, true));
  controls.querySelector(".reel-previous").addEventListener("click", () => change(-1, true));
  playback.addEventListener("click", () => {
    playing = !playing;
    if (playing) hovering = false;
    schedule();
  });
  reel.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      change(event.key === "ArrowLeft" ? -1 : 1, true);
      if (event.target.closest(".reel-caption")) captions[index].focus();
    }
  });
  reel.addEventListener("focusin", (event) => {
    if (event.target.matches(":focus-visible")) {
      playing = false;
      schedule();
    }
  });
  reel.addEventListener("pointerenter", (event) => {
    hovering = event.pointerType === "mouse";
    schedule();
  });
  reel.addEventListener("pointerleave", () => {
    hovering = false;
    schedule();
  });
  motion.addEventListener("change", () => {
    if (motion.matches) playing = false;
    schedule();
  });
  document.addEventListener("visibilitychange", schedule);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      schedule();
    }).observe(reel);
  }
  change(0);
}
