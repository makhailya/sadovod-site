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
document.documentElement.classList.remove("nav-pending");

navigation.addEventListener("click", (event) => {
  const link = event.target.closest("a");
  if (link && narrowHeader.matches && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
    setMenuOpen(false);
    document.querySelector(link.hash)?.focus({ preventScroll: true });
  }
});

document.querySelector(".site-header").addEventListener("keydown", (event) => {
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
  mapButton.parentElement.replaceChildren(map);
  map.focus();
});
