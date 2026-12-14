/* Overview scenes ---------------------------------------------------------------------------------
 * The ePortfolio Overview (overview_scenes.py): one scene per project, a drawing beside a list of
 * speech bubbles, one per program outcome the project shows. As the page scrolls, each outcome's
 * drawn piece travels out of the project's drawing (data-origin: shares of the drawing's width and
 * height) to its place beside its bubble, growing and tilting on the way, like the fish on
 * divyaduraisamy.org's Recipe Finder. Its bubble fades in as it lands.
 *
 * Pieces only go forward: scrolling back up leaves them where they are. A piece leaves when the
 * drawing's origin is options.startAt of the way down the screen, the next ones options.stagger of a
 * screen later each, and lands when its own place reaches options.landAt. Every piece has landed
 * by the time the scene's bottom edge is on screen, or when the page can't scroll any further.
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
    startAt: 0.8,      // a piece leaves when the drawing's origin is this far down the screen
    landAt: 0.6,       // ...and lands when its own place is this far down
    stagger: 0.05,     // each piece leaves this share of the screen height after the one before
    minTravel: 0.22,   // shortest trip, as a share of the screen height
    fromScale: 0.4,    // size when it leaves the drawing
    tilt: 14,          // degrees, up and down
    wiggles: 1.5,      // how many tilts on the way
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
    const points = Array.from(el.querySelectorAll(".p-point")).map((pt) => ({
      piece: pt.querySelector(".p-piece"),
      bubble: pt.querySelector(".p-bubble"),
      best: 0,      // furthest this piece has gone (0 = in the drawing, 1 = landed)
      path: null,
    })).filter((p) => p.piece && p.bubble);
    if (!art || !points.length) return;
    const origin = (el.dataset.origin || "0.5,0.5").split(",").map(Number);
    const scene = { el, art, points, origin };
    this.scenes.push(scene);
    if ("ResizeObserver" in window) new ResizeObserver(() => this.measure(scene)).observe(el);
    this.measure(scene);
  },

  // Distances inside the scene, measured with every piece in its place.
  measure(s) {
    if (!s.el.isConnected) return;
    s.points.forEach((p) => { p.piece.style.transform = ""; });
    const a = s.art.getBoundingClientRect();
    const ox = a.left + a.width * s.origin[0];
    const oy = a.top + a.height * s.origin[1];
    const bottom = s.el.getBoundingClientRect().bottom - oy;
    s.points.forEach((p) => {
      const r = p.piece.getBoundingClientRect();
      const cy = r.top + r.height / 2;
      p.path = { dx: ox - (r.left + r.width / 2), dy: oy - cy, below: cy - oy, bottom };
    });
    this.update(s, false);
  },

  update(s, atEnd) {
    if (!s.el.isConnected) return false;
    const o = this.options;
    const vh = window.innerHeight;
    const a = s.art.getBoundingClientRect();
    const travelled = vh * o.startAt - (a.top + a.height * s.origin[1]);
    s.points.forEach((p, i) => {
      if (!p.path) return;
      const start = i * vh * o.stagger;
      let end = Math.max(start + vh * o.minTravel, p.path.below + vh * (o.startAt - o.landAt));
      end = Math.min(end, Math.max(start + 1, p.path.bottom - vh * (0.97 - o.startAt)));
      const now = atEnd ? 1 : Math.min(1, Math.max(0, (travelled - start) / (end - start)));
      const t = p.best = Math.max(p.best, now);
      if (t >= 1) {
        p.piece.style.transform = "";
        p.piece.style.opacity = "";
        p.bubble.style.opacity = "";
        return;
      }
      const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;  // ease in and out
      const k = 1 - e;
      const size = o.fromScale + (1 - o.fromScale) * e;
      const tilt = Math.sin(t * Math.PI * 2 * o.wiggles) * o.tilt;
      p.piece.style.transform = `translate(${p.path.dx * k}px, ${p.path.dy * k}px) scale(${size}) rotate(${tilt}deg)`;
      p.piece.style.opacity = String(Math.min(1, t / 0.1));
      p.bubble.style.opacity = String(Math.max(0, (t - 0.6) / 0.4));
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
