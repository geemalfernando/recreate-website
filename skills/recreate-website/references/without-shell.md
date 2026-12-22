# When the scripts can't reach the site

Try these in order. Tell the user in one sentence which one you used, because the last two are less exact.

1. **A browser tool that can run JavaScript** (for example Claude in Chrome). Open the page in a new tab, scroll to the bottom and back up, then run the function in `scripts/extract.js`. Wrap it like this: `JSON.stringify((<content of the file>)())`. Take screenshots at a wide and a narrow window size.
2. **A browser tool without JavaScript.** Set the window to about 1440 x 900 and take a full page screenshot. Do the same at about 500 wide. If you can't scroll with the keyboard, click the links in the menu to jump from section to section. Read the page snapshot for the order of the sections. Zoom into the header, one card and the footer to judge sizes and colours.
3. **Screenshots from the user.** Ask for one full page picture on a computer and one on a phone.

A plain web fetch is not enough. It gives you the text and loses the design.

Without `design.json`, estimate from the pictures: compare the text height with something you know, like a 16 px paragraph, and round to normal steps (14, 16, 18, 20, 24, 32, 40, 48, 64). Write your guesses in the plan and mark them as guesses.

Things a page snapshot hides, so check them in the pictures: words shown in capitals by CSS, outlined or very pale background text, and text that moves.

`compare.py` needs a capture folder. If you have none, open your page in the same browser tool at the same sizes and look at both pictures next to each other.
