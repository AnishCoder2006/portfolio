# Portfolio

Personal portfolio of Anish S H, live at **https://portfolio-umber-tau-85.vercel.app**.

One static page with no build step: `index.html` plus `assets/`.

## Preview

Open `index.html` in a browser.

## Updating the résumé

The site serves `resume.pdf` from this folder: it opens from the top bar and downloads from the hero and Contact
buttons as `Anish-S-H-Resume.pdf`. To update it, replace `resume.pdf` with the new file, commit and push.

## Publish for free

**GitHub Pages**

1. Create a public repository named `AnishCoder2006.github.io`.
2. Upload `index.html`, `README.md` and the `assets` folder (and `resume.pdf`).
3. The site is live at https://anishcoder2006.github.io within a minute or two.

**Vercel**

Import the repository at vercel.com/new. There is nothing to configure; it deploys as a static site.

## Edit

- Text: edit `index.html` directly; every section is plain HTML.
- The chaos-drill chart and the before/after rows are drawn from the `phases` and `fixes` arrays in the script at the
  bottom of `index.html`.
- Colours are the variables at the top of the `<style>` block (`--hot` is the orange).
