function setupAppOrbit(orbit) {
  const stage = orbit.querySelector(".orbit-stage");
  const apps = [...stage.querySelectorAll(".orbit-app")];
  const title = orbit.querySelector(".orbit-caption em");
  const detail = orbit.querySelector(".orbit-caption span");
  const playback = orbit.querySelector(".orbit-playback");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const turn = Math.PI * 2;
  const lapSeconds = 56;
  let playing = !reducedMotion.matches;
  let onScreen = true;
  let hovered = null;
  let focused = null;
  let current = null;
  let width = 0;
  let height = 0;
  let phase = 0;
  let previousTime;
  let frame;

  function draw() {
    let front = apps[0];
    let frontDepth = -Infinity;
    apps.forEach((app, index) => {
      const angle = Math.PI / 2 + phase - index * turn / apps.length;
      const side = Math.cos(angle);
      const depth = Math.sin(angle);
      const x = width * .37 * side;
      const y = height * .30 * depth - x * Math.tan(8 * Math.PI / 180);
      const scale = 1 + .15 * depth;
      const tilt = 8 * side;
      app.style.transform = `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0) translate(-50%, -50%) scale(${scale.toFixed(3)}) rotate(${tilt.toFixed(2)}deg)`;
      if (depth > frontDepth) {
        front = app;
        frontDepth = depth;
      }
    });
    const selected = hovered || focused || front;
    if (selected !== current) {
      current?.removeAttribute("data-current");
      selected.setAttribute("data-current", "");
      title.textContent = selected.getAttribute("aria-label");
      detail.textContent = selected.dataset.detail;
      current = selected;
    }
  }

  function tick(now) {
    if (previousTime !== undefined) {
      phase = (phase + Math.min(now - previousTime, 100) * turn / (lapSeconds * 1000)) % turn;
    }
    previousTime = now;
    draw();
    frame = requestAnimationFrame(tick);
  }

  function sync() {
    cancelAnimationFrame(frame);
    previousTime = undefined;
    draw();
    if (playing && !hovered && !focused && onScreen && !document.hidden) {
      frame = requestAnimationFrame(tick);
    }
    const action = playing ? "Pause" : "Play";
    playback.querySelector("b").textContent = action;
    playback.setAttribute("aria-label", action + " app animation");
    playback.toggleAttribute("data-stopped", !playing);
  }

  function measure() {
    width = stage.clientWidth;
    height = stage.clientHeight;
    draw();
  }

  for (const app of apps) {
    app.addEventListener("pointerenter", event => {
      if (event.pointerType === "touch") return;
      hovered = app;
      sync();
    });
    app.addEventListener("pointerleave", () => { hovered = null; sync(); });
    app.addEventListener("focus", () => { focused = app; hovered = null; sync(); });
    app.addEventListener("blur", () => { focused = null; sync(); });
  }
  playback.addEventListener("click", () => { playing = !playing; sync(); });
  reducedMotion.addEventListener("change", () => { playing = !reducedMotion.matches; sync(); });
  document.addEventListener("visibilitychange", sync);
  new ResizeObserver(measure).observe(stage);
  new IntersectionObserver(([entry]) => {
    onScreen = entry.isIntersecting;
    sync();
  }).observe(stage);

  orbit.classList.add("is-ready");
  measure();
  playback.hidden = false;
  sync();
}

const appOrbit = document.querySelector(".app-orbit");
if (appOrbit && "ResizeObserver" in window && "IntersectionObserver" in window) {
  setupAppOrbit(appOrbit);
}
