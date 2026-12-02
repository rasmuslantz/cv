// Reveal the sequence once when a diagram comes into view. The complete route is
// always readable, including when scripting or motion is disabled.
const flowMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const diagrams = document.querySelectorAll(".flow-diagram");

function traceDiagram(diagram) {
  if (flowMotion.matches) return;
  diagram.classList.remove("tracing");
  // Restart the short sequence immediately even after two consecutive replays.
  void diagram.offsetWidth;
  diagram.classList.add("tracing");
}

const flowObserver = "IntersectionObserver" in window
  ? new IntersectionObserver((entries, observer) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          traceDiagram(entry.target);
          observer.unobserve(entry.target);
        }
      }
    }, { threshold: .35 })
  : null;

for (const diagram of diagrams) {
  const button = diagram.querySelector(".flow-replay");
  function syncMotion() {
    button.hidden = flowMotion.matches;
    if (flowMotion.matches) diagram.classList.remove("tracing");
  }
  button.addEventListener("click", () => traceDiagram(diagram));
  flowMotion.addEventListener("change", syncMotion);
  syncMotion();
  flowObserver?.observe(diagram);
}
