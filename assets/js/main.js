const header = document.querySelector(".site-header");
const menuToggle = document.querySelector(".menu-toggle");
const navigation = document.querySelector("#site-nav");
const narrowHeader = matchMedia("(max-width: 920px)");

function setMenuOpen(open) {
  menuToggle.setAttribute("aria-expanded", String(open));
  navigation.hidden = narrowHeader.matches && !open;
}

function updateHeader() {
  const focusInMenu = navigation.contains(document.activeElement);
  const focusOnToggle = document.activeElement === menuToggle;

  menuToggle.hidden = !narrowHeader.matches;
  navigation.classList.toggle("is-collapsible", narrowHeader.matches);
  setMenuOpen(narrowHeader.matches && focusInMenu);

  if (!narrowHeader.matches && focusOnToggle) {
    navigation.querySelector("a").focus();
  }
}

menuToggle.addEventListener("click", () => setMenuOpen(navigation.hidden));
narrowHeader.addEventListener("change", updateHeader);
updateHeader();
header.classList.add("nav-ready");
document.documentElement.classList.remove("nav-pending");

navigation.addEventListener("click", (event) => {
  const link = event.target.closest('a[href^="#"]');
  if (link && narrowHeader.matches && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
    setMenuOpen(false);
    document.querySelector(link.hash)?.focus({ preventScroll: true });
  }
});

header.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
    setMenuOpen(false);
    menuToggle.focus();
  }
});

const mapButton = document.querySelector("#load-map");
mapButton.hidden = false;
mapButton.addEventListener("click", () => {
  const map = document.createElement("iframe");
  map.title = "Расположение магазина на Яндекс Картах";
  map.src = mapButton.dataset.src;
  map.referrerPolicy = "no-referrer";
  mapButton.closest(".map-panel").replaceChildren(map);
  map.focus();
});

const hero = document.querySelector(".hero");
const growth = document.querySelector(".growth");
const motionToggle = document.querySelector(".motion-toggle");
const motionLabel = motionToggle.querySelector("span");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
let heroInView = false;
let motionPaused = false;

function updateMotion() {
  const available = !reducedMotion.matches;
  const awake = available && !motionPaused && !document.hidden;
  motionToggle.hidden = !available;
  motionLabel.textContent = motionPaused ? "Включить анимацию" : "Остановить анимацию";
  motionToggle.classList.toggle("is-paused", motionPaused);
  document.documentElement.classList.toggle("motion-awake", awake);
  hero.classList.toggle("motion-enabled", available);
  hero.classList.toggle("motion-running", awake && heroInView);
  if (!awake) growth.classList.remove("is-revealing");
}

function showBotanicals() {
  const template = document.querySelector("#hero-botanicals");
  template.replaceWith(template.content.cloneNode(true));
}

if ("IntersectionObserver" in window) {
  const sectionLinks = new Map(
    Array.from(navigation.querySelectorAll("a[href^='#']"), link => [
      link.hash === "#top" ? hero : document.getElementById(link.hash.slice(1)), link,
    ]),
  );

  function markActive(link) {
    navigation.querySelector("[aria-current]")?.removeAttribute("aria-current");
    link.setAttribute("aria-current", "location");
  }

  markActive(sectionLinks.get(hero));
  const sectionObserver = new IntersectionObserver(entries => {
    const current = entries.find(entry => entry.isIntersecting);
    if (current) markActive(sectionLinks.get(current.target));
  }, { rootMargin: "-30% 0px -69% 0px" });
  sectionLinks.forEach((link, section) => sectionObserver.observe(section));

  const motionObserver = new IntersectionObserver(entries => {
    heroInView = entries[0].isIntersecting;
    updateMotion();
  }, { threshold: .12 });
  motionObserver.observe(hero);

  const reveals = new IntersectionObserver(entries => {
    entries.forEach(({ target, isIntersecting }) => {
      if (!isIntersecting) {
        target.classList.remove("is-revealing");
        return;
      }

      if (target.classList.contains("has-revealed")) return;
      target.classList.add("has-revealed");
      if (!reducedMotion.matches && !motionPaused && !document.hidden) {
        target.classList.add("is-revealing");
      }
    });
  }, { threshold: .14 });

  reveals.observe(growth);
  document.querySelectorAll(".category, [data-reveal], .assortment-vine, .seasonal-sprout").forEach(element => {
    element.addEventListener("animationend", () => element.classList.remove("is-revealing"), { once: true });
    element.addEventListener("animationcancel", () => element.classList.remove("is-revealing"), { once: true });
    reveals.observe(element);
  });

  motionToggle.addEventListener("click", () => {
    motionPaused = !motionPaused;
    updateMotion();
  });
  document.addEventListener("visibilitychange", updateMotion);
  reducedMotion.addEventListener("change", updateMotion);
  updateMotion();

  // Template images only become eligible for fetch after the initial page load.
  if (document.readyState === "complete") showBotanicals();
  else window.addEventListener("load", showBotanicals, { once: true });
}
