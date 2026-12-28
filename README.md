# Portfolio

Personal site of Anish S H, live at **https://anish-sh.vercel.app**.

Two static pages with no JavaScript and no build step: `index.html` and `open-source.html`, styled by
`assets/site.css`. Vercel deploys every push to `main`.

## Open source data

`.github/workflows/open-source.yml` runs once a day. It asks GitHub for merged pull requests in other people's
repositories and rewrites the marked parts of both pages, such as `<!-- recent -->`. Edits inside those markers are
overwritten.

`data/open-source.json` holds what GitHub doesn't know: project names, descriptions and a one-line note for each pull
request. A new pull request shows its own title until it has a note.

To run it by hand: `python .github/scripts/update_open_source.py`

## Edit

- **Text:** edit the HTML directly, outside the markers.
- **Colours and type:** the variables at the top of `assets/site.css`. Each colour lists its light and dark value.
- **Résumé:** replace `resume.pdf`.

## Preview

Run `python -m http.server` in this folder and open http://localhost:8000. The clean `/open-source` address only
works on Vercel, so open `/open-source.html` locally.
