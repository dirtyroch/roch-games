/** Game covers are hand-built SVGs in /covers (made by design/covers.py). One per game, 920x430. */
export function gameArt(name, uid = "art") {
  const safe = String(name || "").replace(/[^a-z0-9-]/gi, "");
  return `<img class="cover" src="/covers/${safe}.svg" width="920" height="430" alt="" decoding="async" ${uid === "hero" ? 'fetchpriority="high"' : 'loading="lazy"'}>`;
}
