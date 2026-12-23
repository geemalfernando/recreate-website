# Recreate Website: an AI skill that turns a website into clean code

Give your AI coding tool a link or a screenshot. It rebuilds the design as clean HTML and CSS, React, Next.js or Tailwind that you can edit. Good for rebuilding your old site, starting a landing page from a layout you like, or turning a screenshot into code.

It does not guess. It measures the real colours, fonts, spacing and sections, writes new code, and then compares both pages at three screen sizes.

**[See it on the website](https://recreate-website-sigma.vercel.app)**, with a before and after you can drag.

![A portfolio rebuilt with this skill](examples/portfolio/preview.jpg)

*Rebuilt from my own [portfolio](https://my-protofolio-duskey.vercel.app/). The shape is a placeholder for my photo. The code is in [examples/portfolio](examples/portfolio/index.html).*

## Install

**In any AI coding tool** (Codex, Cursor, GitHub Copilot, Gemini CLI, Windsurf, OpenCode, Cline, Claude Code and more), run this in your project:

```
npx skills add geemalfernando/recreate-website
```

It asks which tools you use. You need Node.js. The installer is the open [skills tool from Vercel](https://github.com/vercel-labs/skills), which counts installs without names. Set `DISABLE_TELEMETRY=1` to turn that off.

**By hand:** copy the folder [`skills/recreate-website`](skills/recreate-website) into `.agents/skills/` in your project.

**As a Claude Code plugin**

```
/plugin marketplace add geemalfernando/recreate-website
/plugin install recreate-website@geemal-skills
```

There are two editions. This one has scripts that measure pages exactly. The folder [`directory-edition`](directory-edition) has only instructions, because the Claude directory takes scripts only from verified organisations.

**Claude app:** [download the zip](https://recreate-website-sigma.vercel.app/install), or zip the folder `skills/recreate-website` yourself. Then upload it where you manage your skills.

## Use

Just ask:

- "Rebuild my old site https://my-site.example as one HTML page"
- "Make a landing page for my cafe with a layout like this one: https://..."
- "Turn this screenshot into React and Tailwind"

## What it runs on your computer

Everything is readable in [`scripts`](skills/recreate-website/scripts).

- `capture.py` opens the address you give it in a browser without your logins, takes three screenshots, and saves them with `design.json` in a folder of your project.
- `compare.py` opens your new page and the saved pictures, and writes side-by-side pictures.
- Your AI tool may ask to run `pip install` for Playwright, Pillow and NumPy, in fixed versions.

It sends nothing to me or to any other server, has no tracking, needs no keys, and does not go around bot checks or logins.

## What it will not do

It rebuilds **your own** sites fully. For other people's sites it takes the structure and the feeling, and puts in your name, words, pictures and colours. It does not make copies of login, payment or bank pages of real companies. The rules are in [rights.md](skills/recreate-website/references/rights.md).

## Good to know

- The scripts need Python, a browser, and the three packages above.
- Many chat sandboxes can't open websites. Then the AI uses its browser tool or your screenshots, which is less exact.
- If a site shows a bot check, the skill stops and asks for screenshots.
- Pages behind a login, very long pages (over 12,000 pixels) and heavy 3D or canvas pages are not captured fully.
- `layout_match` compares the big shapes only. Your eyes decide.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The fonts in the example are Outfit and Geist, both under the SIL Open Font License.
