/* Project scenes ----------------------------------------------------------------------------------
 * The ePortfolio's Projects page (project_scenes.py): each project is its drawing beside its
 * write-up, split into points. Each point has a hand-drawn bubble with its heading ("The problem",
 * "What I did") and the text under it. As the page scrolls, each bubble flies out of the drawing
 * (data-origin: shares of the drawing's width and height) to its place, growing and tilting on the
 * way, like the fish on divyaduraisamy.org's Recipe Finder; its text fades in as it lands.
 *
 * A bubble leaves when its place is options.startAt of the way down the screen and lands when its
 * place reaches options.landAt. It only goes forward: scrolling back up leaves it where it is.
 * When the drawing is off screen (phones, where it sits above the text), the bubble slides in from
 * just beside its place instead. Everything lands once the page can't scroll any further.
 *
 * Streamlit scrolls an inner panel, not the window, so positions come from getBoundingClientRect
 * and scroll events are caught from any element. One listener serves every scene, including the
 * new ones Streamlit draws when it reruns. With reduced motion (or no JavaScript) everything just
 * sits in place.
 *
 *     PortfolioScenes.initAll();   // every [data-scene] not started yet
 */
const PortfolioScenes = {
  options: {
    startAt: 0.95,     // a bubble leaves when its place is this far down the screen
    landAt: 0.62,      // ...and lands when its place is this far down
    fromScale: 0.35,   // size when it leaves the drawing
    tilt: 12,          // degrees, up and down
    wiggles: 1,        // how many tilts on the way
    nearby: [-90, 50], // where it starts when the drawing is off screen, relative to its place (px)
  },
  scenes: [],
  frame: null,
  scroller: null,

  initAll() {
    if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    document.querySelectorAll("[data-scene]").forEach((el) => this.add(el));
    if (this.listening) return;
    this.listening = true;
    document.addEventListener("scroll", (e) => this.ask(e.target), { capture: true, passive: true });
    window.addEventListener("resize", () => this.scenes.forEach((s) => this.measure(s)));
  },

  add(el) {
    if (el.dataset.sceneOn) return;
    el.dataset.sceneOn = "on";
    const art = el.querySelector(".p-scene__art");
    const points = Array.from(el.querySelectorAll(".p-point")).map((li) => ({
      li,
      bubble: li.querySelector(".p-bubble"),
      text: li.querySelector(".p-point__text"),
      best: 0,    // furthest this bubble has gone (0 = in the drawing, 1 = landed)
      off: null,  // the bubble's centre inside its point
    })).filter((p) => p.bubble);
    if (!art || !points.length) return;
    const origin = (el.dataset.origin || "0.5,0.5").split(",").map(Number);
    const scene = { el, art, points, origin };
    this.scenes.push(scene);
    if ("ResizeObserver" in window) new ResizeObserver(() => this.measure(scene)).observe(el);
    this.measure(scene);
  },

  measure(s) {
    if (!s.el.isConnected) return;
    s.points.forEach((p) => {
      p.bubble.style.transform = "";
      const li = p.li.getBoundingClientRect();
      const b = p.bubble.getBoundingClientRect();
      p.off = [b.left + b.width / 2 - li.left, b.top + b.height / 2 - li.top];
    });
    this.update(s, false);
  },

  update(s, atEnd) {
    if (!s.el.isConnected) return false;
    const o = this.options;
    const vh = window.innerHeight;
    const a = s.art.getBoundingClientRect();
    const artOnScreen = a.bottom > 0 && a.top < vh && a.width > 0;
    const ox = a.left + a.width * s.origin[0];
    const oy = a.top + a.height * s.origin[1];
    s.points.forEach((p) => {
      if (!p.off) return;
      const li = p.li.getBoundingClientRect();
      const x = li.left + p.off[0];
      const y = li.top + p.off[1];
      const now = atEnd ? 1 : Math.min(1, Math.max(0, (vh * o.startAt - y) / (vh * (o.startAt - o.landAt))));
      const t = p.best = Math.max(p.best, now);
      if (t >= 1) {
        p.bubble.style.transform = "";
        p.bubble.style.opacity = "";
        if (p.text) p.text.style.opacity = "";
        return;
      }
      const dx = artOnScreen ? ox - x : o.nearby[0];
      const dy = artOnScreen ? oy - y : o.nearby[1];
      const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;  // ease in and out
      const k = 1 - e;
      const size = o.fromScale + (1 - o.fromScale) * e;
      const tilt = Math.sin(t * Math.PI * 2 * o.wiggles) * o.tilt;
      p.bubble.style.transform = `translate(${dx * k}px, ${dy * k}px) scale(${size}) rotate(${tilt}deg)`;
      p.bubble.style.opacity = String(Math.min(1, t / 0.1));
      if (p.text) p.text.style.opacity = String(Math.max(0, (t - 0.55) / 0.45));
    });
    return true;
  },

  ask(target) {
    this.scroller = target && target.nodeType === 1 ? target : document.scrollingElement;
    if (this.frame) return;
    this.frame = requestAnimationFrame(() => {
      this.frame = null;
      const el = this.scroller;
      const atEnd = Boolean(el) && el.scrollTop + el.clientHeight >= el.scrollHeight - 4;
      this.scenes = this.scenes.filter((s) => this.update(s, atEnd && el.contains(s.el)));
    });
  },
};
