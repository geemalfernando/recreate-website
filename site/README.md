# The website

Plain HTML, CSS and one small script. No packages to install.

```
node site/build.mjs
npx serve site/dist
```

- `pages/` has the text of each page. The first two lines are the title and the description.
- `public/` is copied as it is.
- `build.mjs` adds the header and footer, and makes the zip of the skill for the Claude app.

Vercel builds every push. A pull request gets its own preview link, and `main` goes live.

The font is Archivo, under the [SIL Open Font License](public/fonts/OFL-Archivo.txt).
