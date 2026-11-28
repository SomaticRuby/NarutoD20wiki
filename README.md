# Naruto d20 Wiki

A searchable, cross-linked wiki for the Naruto d20 tabletop RPG, built from the 1115-page rulebook PDF.

- `site/` — the website. Open `site/index.html` through a local web server
  (`cd site && python3 -m http.server`, then visit http://localhost:8000).
- `pipeline/` — the Python scripts that turn the PDF into the site's data.
  Run order: build.py → merge.py → fixups.py → integrate.py → linker.py → export_site.py
  (parse_tech.py produces the technique data; glossary.py writes glossary.json). The source PDF and extracted text
  are not included.

Core d20 Modern rules text is Open Game Content under the Open Game License v1.0a.

## Official d20 Modern text

`pipeline/msrd.py` (called from `integrate.py`) adds collapsible "Official d20 Modern rules text" boxes using the d20 Modern System Reference Document in `pipeline/msrd/` (Open Game Content under the OGL 1.0a; source: github.com/esemwy/srd-d20modern-md). The site's Open Game License page carries the license text.

## Character builder

`#characters` on the site. `pipeline/builder_data.py` writes `site/builder.json` (class tables, class skills, skills, feats, occupations, races) after `export_site.py`.
The builder's code lives in `pipeline/builder_ui.js` and `pipeline/builder_ui.css`; `pipeline/inject_builder.py` copies them into `site/index.html` between the BUILDER markers.
Characters are saved in the browser (localStorage). They are shared as links or codes that hold the whole sheet (compressed JSON), and backed up as `.naruto-d20.json` files. The site declares the artifact `downloads` capability for file saves.
