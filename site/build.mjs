// Builds the website into site/dist. No packages needed: `node site/build.mjs`
import { cp, mkdir, readdir, readFile, rm, writeFile } from "node:fs/promises";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { crc32, deflateRawSync } from "node:zlib";

const here = dirname(fileURLToPath(import.meta.url)), root = join(here, ".."), out = join(here, "dist");
const host = process.env.VERCEL_PROJECT_PRODUCTION_URL || "localhost:4000";
const site = `https://${host}`;
const { version } = JSON.parse(await readFile(join(root, ".claude-plugin/plugin.json"), "utf8"));

/** A small zip writer, so the download is always the same as the skill in this repo. */
async function zip(folder, name) {
  const files = (await readdir(folder, { recursive: true, withFileTypes: true }))
    .filter(f => f.isFile() && /\.(md|py|js)$/.test(f.name)).map(f => join(f.parentPath, f.name)).sort();
  const parts = [], index = [];
  let at = 0;
  for (const f of files) {
    const data = await readFile(f), small = deflateRawSync(data), path = Buffer.from(`${name}/${relative(folder, f).replaceAll("\\", "/")}`);
    const info = Buffer.alloc(26);   // the part that both headers share
    info.writeUInt16LE(20, 0); info.writeUInt16LE(0x800, 2); info.writeUInt16LE(8, 4); info.writeUInt16LE(0x21, 8);
    info.writeUInt32LE(crc32(data), 10); info.writeUInt32LE(small.length, 14); info.writeUInt32LE(data.length, 18); info.writeUInt16LE(path.length, 22);
    parts.push(Buffer.from("PK\x03\x04", "latin1"), info, path, small);
    const tail = Buffer.alloc(14);
    tail.writeUInt32LE(at, 10);
    index.push(Buffer.from("PK\x01\x02\x14\x00", "latin1"), info, tail, path);
    at += 30 + path.length + small.length;
  }
  const dir = Buffer.concat(index), end = Buffer.alloc(18);
  end.writeUInt16LE(files.length, 4); end.writeUInt16LE(files.length, 6); end.writeUInt32LE(dir.length, 8); end.writeUInt32LE(at, 12);
  return Buffer.concat([...parts, dir, Buffer.from("PK\x05\x06", "latin1"), end]);
}

const first = "/plugin marketplace add geemalfernando/recreate-website", second = "/plugin install recreate-website@geemal-skills";
const command = t => `<div class="code"><pre><code>${t}</code></pre><button class="copy" data-text="${t}">Copy</button></div>`;
const links = [["/how-it-works", "How it works"], ["/install", "Install"], ["/rules", "What you can copy"], ["https://github.com/geemalfernando/recreate-website", "GitHub"]];

const page = (path, title, description, body) => `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${path === "/" ? title : `${title} | Recreate Website`}</title><meta name="description" content="${description}">
${path === "/404" ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${site}${path}">`}
<meta property="og:type" content="website"><meta property="og:title" content="${title}"><meta property="og:description" content="${description}"><meta property="og:image" content="${site}/img/share.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preload" href="/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/style.css"><script src="/site.js" type="module"></script></head>
<body><a class="skip" href="#main">Skip to the text</a><div class="tape" aria-hidden="true"></div>
<header><div class="wrap"><a class="name" href="/">Recreate Website</a><nav aria-label="Main">${links.map(([u, t]) => `<a href="${u}"${u === path ? ' aria-current="page"' : ""}>${t}</a>`).join("")}</nav></div></header>
<main id="main">${body}</main>
<footer><div class="wrap"><p>Made by <a href="https://my-protofolio-duskey.vercel.app/">Geemal Fernando</a>, an IT student in Moratuwa, Sri Lanka, with help from Claude.<br>Not an official Anthropic product.</p><ul><li><a href="/rules#privacy">Privacy</a></li><li><a href="https://github.com/geemalfernando/recreate-website/blob/main/CHANGELOG.md">What's new</a></li><li><a href="https://github.com/geemalfernando/recreate-website/issues">Report a problem</a></li></ul></div></footer></body></html>
`;

await rm(out, { recursive: true, force: true });
await mkdir(out, { recursive: true });
await cp(join(here, "public"), out, { recursive: true });
const download = await zip(join(root, "skills/recreate-website"), "recreate-website");
await writeFile(join(out, "recreate-website.zip"), download);
const paths = [];
for (const file of (await readdir(join(here, "pages"))).sort()) {
  const text = await readFile(join(here, "pages", file), "utf8");
  const [, title, description] = text.match(/^<!-- title: (.+)\ndescription: (.+) -->\n/) ?? [];
  if (!title) throw new Error(`${file} needs a title and a description at the top`);
  const name = file.replace(".html", ""), path = name === "index" ? "/" : `/${name}`;
  const body = text.replace(/^<!--[\s\S]*?-->\n/, "").replace("{{commands}}", command(first) + command(second)).replace("{{version}}", version).replace("{{size}}", Math.ceil(download.length / 1024));
  if (body.includes("{{")) throw new Error(`${file} has a placeholder that nobody fills`);
  await writeFile(join(out, file), page(path, title, description, body));
  if (name !== "404") paths.push(path);
}
await writeFile(join(out, "sitemap.xml"), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${paths.map(p => `<url><loc>${site}${p}</loc></url>`).join("")}</urlset>\n`);
await writeFile(join(out, "robots.txt"), `User-agent: *\nAllow: /\nSitemap: ${site}/sitemap.xml\n`);
console.log(`built ${paths.length} pages and the 404, skill ${version}, zip ${download.length} bytes`);
