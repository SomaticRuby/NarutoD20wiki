# Naruto d20 Wiki

A searchable, cross-linked wiki for the Naruto d20 tabletop RPG, built from the 1115-page rulebook PDF.

- `site/` — the website. Open `site/index.html` through a local web server
  (`cd site && python3 -m http.server`, then visit http://localhost:8000).
- `pipeline/` — the Python scripts that turn the PDF into the site's data.
  Run order: build.py → merge.py → fixups.py → integrate.py → linker.py → export_site.py
  (parse_tech.py produces the technique data; glossary.py writes glossary.json). The source PDF and extracted text
  are not included.

Core d20 Modern rules text is Open Game Content under the Open Game License v1.0a.
