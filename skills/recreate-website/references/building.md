# Details that usually go wrong

**Height.** Pages often look wrong because the space between sections is off, not the sections. Check `box.y` and `box.h` of each section in `design.json` against yours.

**Big titles.** Use `clamp()` between the phone and the desktop size: `font-size: clamp(2.5rem, 1.6rem + 3.6vw, 4rem)`. Set a `max-width` in `ch`, so the lines break in about the same place. Big text needs a smaller line height (1.0 to 1.15) and often slightly negative letter spacing.

**Content width.** The full width is usually a coloured band, and the content inside has a `max-width`. `content` in each section of `design.json` tells you where the content starts and how wide it is. Build both: `section` for the band, a wrapper inside for the content.

**Columns.** Use grid. Check on the tablet picture if three columns become two or one. Don't guess.

**Pictures.** Keep the shape with `aspect-ratio` and `object-fit: cover`. For placeholders use a flat colour or a simple gradient from the palette, never a hotlink to the original site.

**Sticky header.** If `sticky` is true, copy that, and check that it doesn't cover the title when a link jumps to a section (`scroll-margin-top`).

**Menu on the phone.** If links disappear on small screens, build a real menu button with `aria-expanded`. A menu that is just gone is the most common mistake.

**Motion.** Copy one or two movements that matter. Put them inside `@media (prefers-reduced-motion: no-preference)`. The page must look finished without them.

**Contrast.** Text needs 4.5:1 against its background, big text 3:1. If the original is worse, fix it and tell the user.

**Dark mode.** Only build it if the original has it or the user asks.

**React, Next.js, Tailwind.** Put the colours and sizes into the theme and make one component per section. Keep the text in one data file, so the user can change it without touching the layout.
