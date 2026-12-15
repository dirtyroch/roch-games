import { gameArt } from "./art.js";
import { badges, esc, FILTERS, gameHref, loadCatalog, playerLabel, prewarm } from "./catalog.js";
import { setupInstall } from "./pwa.js";

const root = document.querySelector("#home-root");

function heroActions(game) {
  if (game.embed) {
    return `<a class="btn btn-primary" href="${esc(gameHref(game, { play: "1" }))}">Play now</a>`;
  }
  if (game.platform === "roblox") {
    return `<a class="btn btn-primary" href="${esc(game.url)}" target="_blank" rel="noopener noreferrer">Play on Roblox <span class="sr-only">(opens in a new tab)</span></a>`;
  }
  return `<a class="btn btn-primary" href="${esc(gameHref(game))}">Open game</a>`;
}

function badgeHtml(game) {
  return badges(game).map((badge) => {
    const kind = badge.kind === "new" ? "new" : badge.kind === "soon" ? "soon" : "plain";
    return `<span class="badge badge-${kind}">${esc(badge.label)}</span>`;
  }).join("");
}

function tile(game) {
  return `
    <a class="tile" href="${esc(gameHref(game))}" style="--accent:${esc(game.accent)}">
      <div class="cover-wrap">
        ${gameArt(game.art, "tile-" + game.slug)}
        <span class="tile-cta" aria-hidden="true">${game.status === "coming-soon" ? "Take a look" : "Play"} &rarr;</span>
      </div>
      <div class="tile-body">
        <div class="tile-head"><h3 class="tile-title">${esc(game.title)}</h3>${badgeHtml(game) ? `<div class="badges">${badgeHtml(game)}</div>` : ""}</div>
        <p class="tile-tag">${esc(game.tagline)}</p>
        <p class="tile-meta">
          <span class="meta meta-accent">${esc(playerLabel(game))}</span>
          <span class="meta">${esc(game.platform === "roblox" ? "Roblox" : "In the browser")}</span>
        </p>
      </div>
    </a>`;
}

function hero(game, count) {
  return `
    <section class="hero" aria-labelledby="hero-title">
      <div class="hero-copy">
        <p class="eyebrow">Party games · up to 10 players</p>
        <h1 id="hero-title">Game night,<br><span>one link.</span></h1>
        <p class="lede">Everybody joins on their own phone. No accounts, no downloads. Pick a game, share the code, and start playing.</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="#games">Pick a game</a>
          <a class="btn btn-secondary" href="${esc(gameHref(game))}">How to play</a>
        </div>
        <ul class="facts-row" aria-label="Highlights">
          <li>${count} games</li>
          <li>No accounts</li>
          <li>Phone or TV</li>
        </ul>
      </div>
      <a class="featured" href="${esc(gameHref(game))}" style="--accent:${esc(game.accent)}" aria-label="Featured game: ${esc(game.title)}">
        <div class="cover-wrap">${gameArt(game.art, "hero")}</div>
        <div class="featured-body">
          <div>
            <p class="label">Featured</p>
            <h2>${esc(game.title)}</h2>
            <p>${esc(game.tagline)}</p>
          </div>
          <span class="btn btn-primary" aria-hidden="true">${game.embed ? "Play" : "Open"}</span>
        </div>
      </a>
    </section>`;
}

function page(games) {
  const featured = games.find((game) => game.featured) || games[0];
  return `
    ${hero(featured, games.length)}
    <div class="section-row" id="games">
      <h2>All games</h2>
      <p id="catalog-status" aria-live="polite"></p>
    </div>
    <div class="toolbar">
      <div class="filters" role="group" aria-label="Filter by category">
        ${FILTERS.map((filter) => `
          <button class="chip" type="button" data-cat="${esc(filter.id)}" aria-pressed="false">${esc(filter.label)}</button>
        `).join("")}
      </div>
      <form class="search" role="search" autocomplete="off">
        <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#8d92c8" stroke-width="2.4" stroke-linecap="round">
          <circle cx="11" cy="11" r="7"></circle>
          <path d="M20 20l-3.5-3.5"></path>
        </svg>
        <label class="sr-only" for="game-search">Search games</label>
        <input id="game-search" type="search" placeholder="Search games" enterkeyhint="search">
      </form>
    </div>
    <div id="grid" class="grid"></div>`;
}

const ROBLOX_SOON = `
  <div class="empty soon">
    <svg class="soon-art" viewBox="0 0 96 96" aria-hidden="true">
      <rect x="10" y="10" width="76" height="76" rx="18" fill="none" stroke="#a9acd6" stroke-width="4" stroke-dasharray="3 10" stroke-linecap="round"/>
      <g transform="rotate(14 48 48)"><rect x="26" y="26" width="44" height="44" rx="9" fill="#e0457b"/><rect x="38" y="38" width="20" height="20" rx="4" fill="#14152f"/></g>
    </svg>
    <h3>Roblox games are coming soon</h3>
    <p>A new Roblox game is on the way. It will show up here the day it is ready to play.</p>
    <span class="pill pill-soon">Coming soon</span>
    <p></p>
    <button class="btn btn-secondary" type="button" data-clear>See all games</button>
  </div>`;

function readState() {
  const params = new URLSearchParams(window.location.search);
  const requested = params.get("cat") || "all";
  const known = new Set(FILTERS.map((filter) => filter.id));
  return {
    cat: known.has(requested) ? requested : "all",
    q: params.get("q") || "",
  };
}

function matches(game, state) {
  if (state.cat !== "all" && !game.categories.includes(state.cat)) return false;
  const query = state.q.trim().toLowerCase();
  if (!query) return true;
  const haystack = [game.title, game.tagline, game.description, game.players, game.where, ...game.categories]
    .join(" ")
    .toLowerCase();
  return haystack.includes(query);
}

function start(games) {
  root.innerHTML = page(games);
  const state = readState();
  const grid = root.querySelector("#grid");
  const status = root.querySelector("#catalog-status");
  const input = root.querySelector("#game-search");
  const chips = [...root.querySelectorAll("[data-cat]")];
  input.value = state.q;

  function draw() {
    const shown = games.filter((game) => matches(game, state));
    chips.forEach((chip) => chip.setAttribute("aria-pressed", String(chip.dataset.cat === state.cat)));
    status.textContent = state.cat === "Roblox" && !shown.length
      ? "Coming soon"
      : shown.length === games.length ? `${games.length} games` : `${shown.length} of ${games.length}`;
    if (shown.length) {
      grid.innerHTML = shown.map(tile).join("");
    } else if (state.cat === "Roblox" && !state.q.trim()) {
      grid.innerHTML = ROBLOX_SOON;
    } else {
      grid.innerHTML = `<div class="empty"><p>No games match that search.</p><button class="btn btn-secondary" type="button" data-clear>Show every game</button></div>`;
    }

    const url = new URL(window.location.href);
    if (state.cat === "all") url.searchParams.delete("cat");
    else url.searchParams.set("cat", state.cat);
    if (state.q) url.searchParams.set("q", state.q);
    else url.searchParams.delete("q");
    const next = `${url.pathname}${url.search}${url.hash}`;
    if (`${window.location.pathname}${window.location.search}${window.location.hash}` !== next) {
      history.replaceState(null, "", next);
    }
  }

  root.addEventListener("click", (event) => {
    const chip = event.target.closest("[data-cat]");
    if (chip) {
      state.cat = chip.dataset.cat;
      draw();
    }
    if (event.target.closest("[data-clear]")) {
      state.cat = "all";
      state.q = "";
      input.value = "";
      draw();
      input.focus();
    }
  });

  input.addEventListener("input", () => {
    state.q = input.value;
    draw();
  });

  root.querySelector(".search").addEventListener("submit", (event) => event.preventDefault());

  window.addEventListener("keydown", (event) => {
    if (event.key === "/" && document.activeElement !== input) {
      event.preventDefault();
      input.focus();
    }
  });

  draw();
}

setupInstall();

loadCatalog()
  .then((games) => {
    prewarm(games);
    start(games);
  })
  .catch(() => {
    root.innerHTML = `<p class="error">The games didn't load. Refresh the page in a moment.</p>`;
  });
