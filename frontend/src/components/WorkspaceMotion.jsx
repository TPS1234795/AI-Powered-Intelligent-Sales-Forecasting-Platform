import { useEffect } from "react";

const cards = ".sg-panel, .card, .m3-panel, .m3-cover";

export default function WorkspaceMotion() {
  useEffect(() => {
    const root = document.getElementById("root");
    const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (!window.IntersectionObserver || !window.MutationObserver || !Element.prototype.animate) return;
    const seen = new WeakSet();
    const running = new Set();
    const observer = new IntersectionObserver(entries => {
      for (const {target, isIntersecting} of entries) {
        if (!isIntersecting) continue;
        observer.unobserve(target);
        if (preference.matches || seen.has(target)) continue;
        seen.add(target);
        const animation = target.animate([
          {opacity: .42, transform: "translateY(13px)"},
          {opacity: 1, transform: "translateY(0)"},
        ], {duration: 300, easing: "cubic-bezier(.2,.7,.2,1)"});
        running.add(animation);
        animation.finished.then(() => running.delete(animation), () => running.delete(animation));
      }
    }, {rootMargin: "0px 0px -2% 0px"});

    function watch(element) {
      if (element.matches(cards) && element.closest(".page-content") && !element.parentElement?.closest(cards) && !seen.has(element))
        observer.observe(element);
    }
    function visit(node, callback) {
      if (!(node instanceof Element)) return;
      if (node.matches(cards)) callback(node);
      node.querySelectorAll(cards).forEach(callback);
    }
    const mutations = new MutationObserver(records => {
      for (const record of records) {
        record.removedNodes.forEach(node => visit(node, element => observer.unobserve(element)));
        record.addedNodes.forEach(node => visit(node, watch));
      }
    });
    function applyPreference() {
      mutations.disconnect();
      observer.disconnect();
      for (const animation of running) animation.cancel();
      if (!preference.matches) {
        visit(root, watch);
        mutations.observe(root, {childList:true, subtree:true});
      }
    }
    applyPreference();
    preference.addEventListener("change",applyPreference);
    return () => {
      preference.removeEventListener("change",applyPreference);
      mutations.disconnect();
      observer.disconnect();
      for (const animation of running) animation.cancel();
    };
  }, []);
  return null;
}
