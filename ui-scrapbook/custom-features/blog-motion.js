/* Blog motion -------------------------------------------------------------------------------------
 * The ePortfolio's Blog page (blog_page.py), two slow, hand-drawn touches:
 *
 *  - KOVU walks as you read: Divya's drawing of herself walking KOVU (.b-walk) sits along the bottom
 *    of the screen and moves from left to right as the post is read, leaving a line behind them.
 *    It turns around when you scroll back up, bobs while you scroll, and fades away once the post
 *    has been read to the end. Its place is set through the CSS variable --p (0 to 1).
 *  - Drawings beside sections: each project drawing (.b-fig) rises into view the first time it
 *    scrolls onto the screen; the page CSS keeps it swaying slowly after that.
 *
 * Streamlit scrolls an inner panel, not the window, so positions come from getBoundingClientRect
 * and scroll events are caught from any element. With reduced motion KOVU still marks the reading
 * place (that's position, not animation) but doesn't bob or turn, and the drawings just sit there.
 *
 *     BlogMotion.init();   // the post with id="b-post"
 */
const BlogMotion = {
  init(id = "b-post") {
    const post = document.getElementById(id);
    if (!post || post.dataset.motion) return;
    post.dataset.motion = "on";
    const reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const figs = Array.from(post.querySelectorAll(".b-fig"));
    if (!reduced && figs.length) {
      post.classList.add("b-js");
      if ("IntersectionObserver" in window) {
        const seen = new IntersectionObserver((entries) => entries.forEach((e) => {
          if (!e.isIntersecting) return;
          e.target.classList.add("is-in");
          seen.unobserve(e.target);
        }), { threshold: 0.2 });
        figs.forEach((f) => seen.observe(f));
      } else {
        figs.forEach((f) => f.classList.add("is-in"));
      }
    }

    const walk = post.querySelector(".b-walk");
    if (!walk) return;
    let last = -1;
    let frame = null;
    let still = null;

    const update = () => {
      frame = null;
      if (!post.isConnected) {
        document.removeEventListener("scroll", ask, true);
        window.removeEventListener("resize", ask);
        return;
      }
      const r = post.getBoundingClientRect();
      const vh = window.innerHeight;
      const p = Math.min(1, Math.max(0, (vh * 0.2 - r.top) / Math.max(1, r.height - vh * 0.6)));
      walk.style.setProperty("--p", p.toFixed(4));
      walk.classList.toggle("is-done", r.bottom < vh * 0.55);
      if (!reduced && last >= 0 && Math.abs(p - last) > 0.0005) {
        walk.classList.toggle("is-back", p < last);
        walk.classList.add("is-walking");
        clearTimeout(still);
        still = setTimeout(() => walk.classList.remove("is-walking"), 400);
      }
      last = p;
    };
    const ask = () => { if (!frame) frame = requestAnimationFrame(update); };

    document.addEventListener("scroll", ask, { capture: true, passive: true });
    window.addEventListener("resize", ask);
    update();
  },
};
