// Scroll reveal, sticky nav shadow and the "who it's for" tabs. Nothing else.
document.documentElement.classList.add('js');
(() => {
  const items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach((el) => el.classList.add('in')); return; }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      // A small stagger for items side by side
      const sibs = [...e.target.parentElement.children].filter((c) => c.classList.contains('reveal'));
      e.target.style.transitionDelay = `${Math.min(sibs.indexOf(e.target), 5) * 70}ms`;
      e.target.classList.add('in');
      io.unobserve(e.target);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  items.forEach((el) => io.observe(el));
})();
(() => {
  const nav = document.querySelector('.nav');
  const on = () => nav.classList.toggle('scrolled', scrollY > 8);
  addEventListener('scroll', on, { passive: true }); on();
})();
(() => {
  const tabs = [...document.querySelectorAll('[role=tab]')];
  const pick = (t) => {
    tabs.forEach((x) => {
      const sel = x === t;
      x.setAttribute('aria-selected', sel);
      x.tabIndex = sel ? 0 : -1;
      document.getElementById(x.getAttribute('aria-controls')).hidden = !sel;
    });
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => pick(t));
    t.addEventListener('keydown', (e) => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      const n = tabs[(i + d + tabs.length) % tabs.length];
      pick(n); n.focus();
    });
  });
})();
document.getElementById('yr').textContent = new Date().getFullYear();
