/* ═══════════════════════════════════════════════════
   滾動驅動影片與互動腳本（外部模組，符合嚴格 CSP script-src 'self'）
   hero.mp4 以全關鍵影格（-g 1）編碼，每一格都可即時 seek，
   LERP 負責把離散滾動事件磨成連續運鏡；採事件驅動 rAF，靜止時停止排程以省電。
   ═══════════════════════════════════════════════════ */
document.documentElement.classList.add('js');

const LERP_TAU = 8;
const SNAP = 0.002;
const TAIL = 0.06;

const track = document.getElementById('track');
const video = document.getElementById('hv');
const nav = document.getElementById('nav');
const cue = document.getElementById('cue');
const hs1 = document.getElementById('hs1');
const hs2 = document.getElementById('hs2');
const hs3 = document.getElementById('hs3');

const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

let span = 1;
let lastMeasureW = innerWidth;
let lastMeasureH = innerHeight;
const measure = (force = false) => {
  if (!track) return;
  // 手機捲動時網址列伸縮只會帶來微幅高度變化，不重算 span 以免進度條跳格。
  if (!force && innerWidth === lastMeasureW && Math.abs(innerHeight - lastMeasureH) < 120) return;
  lastMeasureW = innerWidth;
  lastMeasureH = innerHeight;
  span = Math.max(1, track.offsetHeight - innerHeight);
};
measure(true);

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const progress = () => clamp(scrollY / span, 0, 1);

/* 段落序列：前一段完全淡出，下一段才進場 */
function opacities(p) {
  const s1 = p < 0.20 ? 1 : Math.max(0, 1 - (p - 0.20) / 0.08);
  let s2;
  if (p < 0.32) s2 = 0;
  else if (p < 0.40) s2 = (p - 0.32) / 0.08;
  else if (p < 0.55) s2 = 1;
  else s2 = Math.max(0, 1 - (p - 0.55) / 0.08);
  const s3 = p < 0.67 ? 0 : (p < 0.75 ? (p - 0.67) / 0.08 : 1);
  return [s1, s2, s3];
}

let dur = 0;
let cur = 0;
let tgt = 0;
let lastT = performance.now();
let rafId = 0;
let lastNavClass = '';

function setHeroSection(el, opacity) {
  if (!el) return;
  el.style.opacity = String(opacity);
  el.setAttribute('aria-hidden', opacity < 0.02 ? 'true' : 'false');
}

function canSeekVideo() {
  if (!video || dur <= 0 || video.readyState < 2) return false;
  try {
    if (!video.seekable || video.seekable.length === 0) return false;
    return video.seekable.end(video.seekable.length - 1) > 0;
  } catch {
    return false;
  }
}

function step(now) {
  rafId = 0;
  const dt = Math.min(0.1, Math.max(0, (now - lastT) / 1000));
  lastT = now;
  const p = progress();

  const [o1, o2, o3] = opacities(p);
  setHeroSection(hs1, o1);
  setHeroSection(hs2, o2);
  setHeroSection(hs3, o3);
  if (cue) cue.style.opacity = p < 0.05 ? '1' : '0';

  const past = scrollY > span - 4;
  const nextNavClass = 'nav ' + (past ? 'solid' : (p > 0.62 ? 'dark' : 'light'));
  if (nav && nextNavClass !== lastNavClass) {
    nav.className = nextNavClass;
    lastNavClass = nextNavClass;
  }

  let needsMore = false;
  if (canSeekVideo()) {
    // 尾端留 TAIL 秒不 seek —— 最後一格在部分瀏覽器會解出綠屏
    tgt = p * Math.max(0, dur - TAIL);
    if (reduced) {
      cur = tgt;
    } else {
      cur += (tgt - cur) * (1 - Math.exp(-dt * LERP_TAU));
      if (Math.abs(tgt - cur) < SNAP) cur = tgt;
      else needsMore = true;
    }
    if (!video.seeking && Math.abs(video.currentTime - cur) > 0.008) {
      try {
        video.currentTime = cur;
      } catch {
        // 瀏覽器尚未允許 seek（例如低耗電限制）：下一次捲動或事件再試。
      }
    }
  }

  if (needsMore) {
    rafId = requestAnimationFrame(step);
  }
}

function kick() {
  if (!rafId) {
    lastT = performance.now();
    rafId = requestAnimationFrame(step);
  }
}

const readDur = () => {
  if (video && Number.isFinite(video.duration) && video.duration > 0) {
    dur = video.duration;
    kick();
  }
};
if (video) {
  video.addEventListener('loadedmetadata', readDur);
  video.addEventListener('loadeddata', kick);
  video.addEventListener('durationchange', readDur);
  readDur();
}

addEventListener('scroll', kick, { passive: true });
addEventListener('resize', () => { measure(false); kick(); });
addEventListener('orientationchange', () => { measure(true); kick(); });
kick();

/* 手機選單（含 dialog 無障礙、inert 與焦點迴圈） */
const menu = document.getElementById('menu');
const burger = document.getElementById('burger');
const menuClose = document.getElementById('menuClose');
const mainEl = document.getElementById('main-content');
const footerEl = document.querySelector('footer');
let menuOpen = false;

function focusablesInMenu() {
  return menu ? [...menu.querySelectorAll('button, a[href], [tabindex]:not([tabindex="-1"])')] : [];
}

const setMenu = (open) => {
  if (!menu || !burger) return;
  if (menuOpen === open) return;
  menuOpen = open;
  menu.classList.toggle('open', open);
  menu.setAttribute('aria-hidden', String(!open));
  if (open) menu.removeAttribute('inert');
  else menu.setAttribute('inert', '');
  if (mainEl) mainEl.inert = open;
  if (footerEl) footerEl.inert = open;
  burger.setAttribute('aria-expanded', String(open));
  document.body.style.overflow = open ? 'hidden' : '';
  menu.querySelectorAll('nav a').forEach((a, i) => {
    a.style.transitionDelay = open ? (i * 60 + 80) + 'ms' : '0ms';
  });
  if (open) {
    menuClose?.focus();
  } else {
    burger.focus();
  }
};

burger?.addEventListener('click', () => setMenu(true));
menuClose?.addEventListener('click', () => setMenu(false));
menu?.querySelectorAll('nav a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
addEventListener('keydown', (e) => {
  if (!menuOpen) return;
  if (e.key === 'Escape') {
    e.preventDefault();
    setMenu(false);
    return;
  }
  if (e.key === 'Tab') {
    const els = focusablesInMenu();
    if (els.length === 0) return;
    const first = els[0];
    const last = els[els.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }
});

/* 區塊進場 */
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        const parent = entry.target.parentElement;
        const sibs = parent ? [...parent.querySelectorAll('.rise')] : [];
        entry.target.style.transitionDelay = Math.min(Math.max(0, sibs.indexOf(entry.target)), 6) * 90 + 'ms';
        entry.target.classList.add('in');
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.16, rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('.rise').forEach((el) => io.observe(el));
} else {
  document.querySelectorAll('.rise').forEach((el) => el.classList.add('in'));
}
