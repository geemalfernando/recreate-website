# Recreate website

A Claude skill. Give Claude a web address or a screenshot, and it rebuilds the design as clean code you can edit.

It does not guess. It measures the real colours, fonts, spacing and sections, writes new code, and then compares both pages at three screen sizes.

![A portfolio rebuilt with this skill](examples/portfolio/preview.jpg)

*Rebuilt from my own [portfolio](https://my-protofolio-duskey.vercel.app/). The shape is a placeholder for my photo. The code is in [examples/portfolio](examples/portfolio/index.html).*

## Install

**Claude Code**

```
/plugin marketplace add geemalfernando/recreate-website
/plugin install recreate-website@geemal-skills
```

**Claude app:** download this repo, zip the folder `skills/recreate-website`, and upload the zip where you manage your skills.

## Use

Just ask:

- "Rebuild my old site https://my-site.example as one HTML page"
- "Make a landing page for my cafe with a layout like this one: https://..."
- "Turn this screenshot into React and Tailwind"

## What it will not do

It rebuilds **your own** sites fully. For other people's sites it takes the structure and the feeling, and puts in your name, words, pictures and colours. It does not make copies of login, payment or bank pages of real companies. The rules are in [rights.md](skills/recreate-website/references/rights.md).

## Good to know

- The scripts need Python, a browser, and `pip install playwright pillow numpy`.
- Many chat sandboxes can't open websites. Then Claude uses its browser tool or your screenshots, which is less exact.
- If a site shows a bot check, the skill stops and asks for screenshots.
- Pages behind a login, very long pages (over 12,000 pixels) and heavy 3D or canvas pages are not captured fully.
- `layout_match` compares the big shapes only. Your eyes decide.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The fonts in the example are Outfit and Geist, both under the SIL Open Font License.
