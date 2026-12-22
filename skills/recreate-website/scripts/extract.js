// Runs inside the page. Measures the design: colours, type, spacing, sections. It copies no source code.
() => {
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== "hidden" && s.display !== "none" && +s.opacity > 0.05; };
  const probe = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  // the canvas turns any CSS colour (oklch, lab, names) into plain numbers
  const hex = c => { probe.clearRect(0, 0, 1, 1); probe.fillStyle = "#000"; probe.fillStyle = c; probe.fillRect(0, 0, 1, 1); const [r, g, b, a] = probe.getImageData(0, 0, 1, 1).data; return a < 13 ? null : "#" + [r, g, b].map(x => x.toString(16).padStart(2, "0")).join(""); };
  const add = (m, k, n = 1) => { if (k) m[k] = (m[k] || 0) + n; };
  const top = (m, n) => Object.entries(m).sort((a, b) => b[1] - a[1]).slice(0, n).map(([value, weight]) => ({ value, weight: Math.round(weight) }));
  const box = e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y + scrollY), w: Math.round(r.width), h: Math.round(r.height) }; };
  const all = [...document.querySelectorAll("body, body *")].slice(0, 6000).filter(vis);
  const bg = {}, ink = {}, border = {}, radius = {}, shadow = {}, gap = {}, type = {}, family = {}, motion = {};
  for (const e of all) {
    const s = getComputedStyle(e), r = e.getBoundingClientRect(), area = r.width * r.height;
    add(bg, hex(s.backgroundColor), area / 1000);
    if (s.borderTopWidth !== "0px" && s.borderTopStyle !== "none") add(border, hex(s.borderTopColor));
    if (s.borderRadius !== "0px") add(radius, s.borderRadius);
    if (s.boxShadow !== "none") add(shadow, s.boxShadow);
    if (/flex|grid/.test(s.display) && s.gap !== "normal" && s.gap !== "0px") add(gap, s.gap);
    if (s.animationName !== "none") add(motion, `${s.animationName} ${s.animationDuration}`);
    const text = [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.data.trim()).join("");
    if (text) {
      add(ink, hex(s.color), text.length);
      add(family, s.fontFamily, text.length);
      add(type, [e.tagName.toLowerCase(), s.fontSize, s.fontWeight, s.lineHeight, s.letterSpacing, s.textTransform].join(" | "), text.length);
    }
  }
  // Sections: go down through wrappers until a level has several big blocks
  let root = document.querySelector("main") || document.body;
  const big = e => [...e.children].filter(c => vis(c) && c.getBoundingClientRect().height > 60 && c.getBoundingClientRect().width > innerWidth * 0.4);
  while (big(root).length === 1) root = big(root)[0];
  const bars = [...document.querySelectorAll("header, footer, nav")].filter(e => vis(e) && !root.contains(e) && !e.contains(root));
  // keep only the outer bar. A header with height 0 around a floating menu is not visible, so then the menu counts
  const outside = bars.filter(e => !bars.some(o => o !== e && o.contains(e)));
  const inside = big(root);
  const blocks = [...new Set([...outside, ...(inside.length ? inside : vis(root) && root.innerText.trim() ? [root] : [])])].sort((a, b) => box(a).y - box(b).y).slice(0, 40);
  const columns = e => { let best = 1; for (const c of [e, ...e.querySelectorAll("*")].slice(0, 400)) { const s = getComputedStyle(c); if (!/flex|grid/.test(s.display)) continue; const kids = [...c.children].filter(vis).map(k => k.getBoundingClientRect()).filter(k => k.width > 80 && k.height > 40); if (kids.length > 1) best = Math.max(best, kids.filter(k => Math.abs(k.top - kids[0].top) < 12).length); } return best; };
  // where the real content starts and ends, because a section is often a full width band around it
  const content = e => { const r = [...e.querySelectorAll("h1,h2,h3,p,li,img,a,button,input")].filter(vis).slice(0, 300).map(k => k.getBoundingClientRect()).filter(k => k.left >= 0 && k.right <= innerWidth + 1); return r.length ? { left: Math.round(Math.min(...r.map(k => k.left))), width: Math.round(Math.max(...r.map(k => k.right)) - Math.min(...r.map(k => k.left))) } : null; };
  const sections = blocks.map(e => { const s = getComputedStyle(e); return {
    content: content(e),
    tag: e.tagName.toLowerCase(), role: e.getAttribute("role") || undefined, box: box(e), background: hex(s.backgroundColor), has_background_image: s.backgroundImage !== "none",
    sticky: /sticky|fixed/.test(s.position), padding: s.padding, columns: columns(e),
    headings: [...e.querySelectorAll("h1,h2,h3")].filter(vis).slice(0, 8).map(h => ({ level: h.tagName, text: h.innerText.replace(/\s+/g, " ").trim().slice(0, 60) })),
    words: (e.innerText || "").split(/\s+/).filter(Boolean).length,
    counts: Object.fromEntries(["a", "button", "img", "svg", "video", "form", "input", "li", "table"].map(t => [t, e.querySelectorAll(t).length]).filter(x => x[1])) }; });
  const widths = {}; for (const e of all) { const m = getComputedStyle(e).maxWidth; if (/px$/.test(m) && parseFloat(m) >= 480) add(widths, Math.round(parseFloat(m)) + "px"); }
  const points = new Set(); let unreadable = 0;
  for (const sheet of document.styleSheets) { try { for (const r of sheet.cssRules) if (r.media) for (const m of r.media.mediaText.matchAll(/(?:width[^)]*?)(\d+(?:\.\d+)?(?:px|em|rem))/g)) points.add(m[1]); } catch { unreadable++; } }
  const inputs = [...document.querySelectorAll("input")];
  const sensitive = [];
  if (inputs.some(i => i.type === "password")) sensitive.push("password");
  if (inputs.some(i => /cc-|card.?num|cvc|cvv|iban/i.test(`${i.autocomplete} ${i.name} ${i.id}`))) sensitive.push("payment");
  if (inputs.some(i => /one-time-code|otp/i.test(`${i.autocomplete} ${i.name} ${i.id}`))) sensitive.push("one-time code");
  const b = getComputedStyle(document.body);
  return {
    title: document.title, language: document.documentElement.lang || null, viewport: { w: innerWidth, h: innerHeight }, page_height: document.documentElement.scrollHeight,
    sideways_scroll: document.documentElement.scrollWidth > innerWidth + 1, sensitive_forms: sensitive,
    body: { background: hex(b.backgroundColor) || "#ffffff", color: hex(b.color), font: b.fontFamily, size: b.fontSize, line_height: b.lineHeight },
    colors: { backgrounds: top(bg, 10), text: top(ink, 8), borders: top(border, 5) }, fonts: top(family, 5), type_scale: top(type, 14),
    shapes: { radius: top(radius, 6), shadows: top(shadow, 5), gaps: top(gap, 8), max_widths: top(widths, 5) }, motion: top(motion, 8),
    breakpoints: [...points].sort((a, b) => parseFloat(a) - parseFloat(b)), unreadable_stylesheets: unreadable, sections,
    images: [...document.querySelectorAll("img")].filter(vis).slice(0, 40).map(i => ({ ...box(i), shape: (i.naturalWidth / (i.naturalHeight || 1)).toFixed(2), alt: (i.alt || "").slice(0, 60), round: getComputedStyle(i).borderRadius })),
  };
}
