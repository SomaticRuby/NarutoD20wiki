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

## Race and statblock layouts

Race entries and statblocks are drawn from the normal page text when a page is shown (`pipeline/blocks_ui.js` and `blocks_ui.css`, injected by `inject_npc.py`). The page data is not changed.

- A run of "Label: text" paragraphs that describes a race (size, ability modifiers, speed and so on) becomes a trait card: quick-fact tiles, colour-coded ability modifiers, a two-column list of traits and a language strip. A page with three or more races gets a comparison table at the top.
- A statblock in either book format becomes a statblock card with Defense, Offense, Statistics, Gear and Ecology sections. Each card has an "Open in the NPC builder" button. A creature's ability paragraphs ("Improved Grab (Ex): …", racial skill notes and the like) are moved into a Special abilities section of the card they belong to, so they print with it and are copied into the NPC builder's notes. Abilities written before a statblock (Creatures Compendium style, under Combat) apply to every statblock that follows until new abilities appear; abilities written straight after a core-book statblock belong to that statblock only.

## NPC builder

`#npcs` on the site (World & GM menu). It makes statblocks for classed NPCs and creatures (creature types, minion/elite/boss/solo roles), saved in the browser and exported as text, Discord-formatted text or printed cards. Code: `pipeline/npc_ui.js` and `pipeline/npc_ui.css`, copied into `site/index.html` by `pipeline/inject_npc.py` (run after `inject_builder.py`). It reuses `builder.json`.

Table repairs: `pipeline/table_fixes.py` runs after `export_site.py` and before `npc_presets.py`. It splits the merged Will Save / Special column in the NPC class tables (Enforcer, Marksman, Expert), rebuilds the animal companion speed table header, moves Animal Companions onto their own page (it was attached to Thunder God Avatar), and turns the Monsters by CR list into a linked table.

Importing: the "Start from the book or a statblock" button lists 215 statblocks from the core book and supplements (`site/presets.json`, made by `pipeline/npc_presets.py` after `export_site.py`) and also reads pasted statblocks in either book format. The parser is `pipeline/npc_import.js`. An imported statblock keeps the printed numbers: where the builder's maths differs, the difference goes into the misc and bonus fields, so feats added afterwards (Toughness, Alertness, Weapon Focus and so on) change the totals on top of the book's.
Characters are saved in the browser (localStorage). They are shared as links or codes that hold the whole sheet (compressed JSON), and backed up as `.naruto-d20.json` files. The site declares the artifact `downloads` capability for file saves.

## Supplements

The wiki also includes ten free Naruto d20 supplements (Portfolio of Prestige I, III, IV; Way of the Master; Sage's Handbook;
Playwright's Primer; Relics Repository; Conjurer's Codex Limited Edition and Demon Clown; Creatures Compendium; Gamemaster's Helper Volume I).
Pipeline: `ex_supp.py` (extract) → `supp_build.py` (build.py in supplement mode) → `supp_post.py` (sorting, table repairs,
book overview pages) → `supp_tech.py` (techniques) → `supp_insert.py` (after integrate.py, before linker.py).
Each page and technique carries its source book; the sidebar has a book filter.

## Browse pickers (builder)
`picker_ui.js` / `picker_ui.css` (injected by `inject_npc.py`) replace the long drop-downs with a searchable window for feats, techniques, occupations and races, in both the character builder and the NPC builder. `builder_data.py` adds to each feat a one-line summary (`s`, from the Feats summary table or the feat's Benefit line), prerequisites (`pre`), theme categories (`th`) and source (`src`); occupations, races and classes get a summary too. Prerequisites are checked against the sheet (ability scores, base attack bonus, skill ranks, feats, level); anything else, such as class features, shows grey for the player to check.

## Feat effects on the character sheet
`featFx()` in `builder_ui.js` applies feats with a fixed bonus (checked against the book's text): the +2 skill feats (`SKILL_FEATS` in `npc_ui.js`), Great Fortitude, Lightning Reflexes, Iron Will, Improved Initiative, Improved Chakra Pool (stacks), Renown, Low Profile, Windfall's Profession bonus, Harmony, the four technique Adept feats (skill +2 and save DC +1), and Genius Ninja when written with its type, e.g. `Genius Ninja (Ninjutsu)`. Totals show "incl. +2 Acrobatic" under them. Feats that need a choice or apply only in some situations (Toughness, Windfall's wealth, Genin/Chuunin/Jounin, Educated, Weapon Focus, Dodge…) are listed under the feats with what to type where.

## Link context fixes
`link_fixes.py` runs after `table_fixes.py` and corrects links the name-matcher got wrong because of context: a link that is part of a longer name moves to that name when the wiki has it ("Sage" → "Sage Trance", "Weapon Focus" → "Greater Weapon Focus" in Shinobi Swordsman text); pages named with ordinary words (Sage, Expert, Dragon, Enforcer…) aren't linked inside other names ("Iron Sage", "Trap Expert", "Dragon Flash"); lowercase "advanced seal(s)" — the physical seal — links to Craft (calligraphy), where they are made, while "Advanced Seals" as a technique subtype keeps the subtype link; plus a few one-offs (e.g. "Critical" as a village condition, "combat techniques"). Re-runnable; it prints what it changed.

## Race, occupation and the checklist
`builder_data.py` parses each race (ability modifiers, size, speed, natural armor, racial skill bonuses, bonus feats, level adjustment, other traits) and each occupation (age, class-skill choices, bonus feat choices, Wealth and Reputation increases, Ninja Technician's pre-selected skills and feat). The Samurai occupation, printed inside Ninja Technician's section, is added as its own entry. The sheet applies them: racial ability adjustments in their own column, size and natural armor in Defense and attacks, ±4 Hide for size, racial skill bonuses, chosen occupation class skills (+1 if already a class skill), Reputation, and race/occupation bonus feats (which don't count against the feat allowance). The checklist at the top of an editable sheet lists what's left: race, occupation and their choices, feats against the allowance (1 + 1 per 3 levels + class bonus feats from the class tables), talents, skill points, rank limits, unmet feat prerequisites, hit points, technique rank above level, ability increases, and level adjustment.

### Talents and class abilities
- Each basic class on the character sheet has a talent section that shows how many talents you have chosen out of how many your level allows. Its "Choose a talent…" button opens a browser grouped by talent tree, with ✓/✗ prerequisite checks.
- Talents that change numbers are added to the sheet automatically: the Taijutsu, Ninjutsu, Chakra Control and Genjutsu trees, Endurance, Healing Knack, Skill Emphasis and Savant. The rest go in the "add these yourself" list.
- Every class lists its abilities up to your current level, with links to their rules. Data comes from `builder_data.py` (`tal` and `ab` on each class).
- The checklist flags talents you still need to choose, unmet prerequisites, and duplicate talents.

### Equipment from the wiki
- `builder_data.py` reads the Equipment chapter's tables into `builder.json` under `eq`: 70 weapons and explosives (`w`), 17 armors including the New Armor supplement (`a`), and 107 pieces of gear, ammunition and shinobi drugs (`g`). Each item links to its rules where the book describes it.
- Character sheet:
  - Each weapon slot has a "Choose weapon…" button that fills in its stats and works out the attack bonus: melee or ranged, −4 without the group's proficiency feat, +1 for a matching Weapon Focus, and the armor penalty when not proficient with your armor. It also notes the Str bonus to damage.
  - "Choose armor…" fills in the armor fields. The Defense equipment bonus is then calculated, using the nonproficient bonus without Armor Proficiency.
  - "Browse gear…" adds items with their weight, and the section shows the total weight carried.

### Advanced and prestige class labels
`pipeline/class_kind.py` runs after `link_fixes.py`. It marks each class page in chapter 9 as an advanced class (17) or a prestige class (27), using the page's own wording ("The following information pertains to the X prestige class"), and stores it as `ck` on the page. The sidebar list and the page heading show this as a coloured tag.

Link fix for "Perform check": `link_fixes.py` rule 5 points technique "Perform check" mentions at the Perform requirements rules, or unlinks them on that rules page itself. In this book, a Perform check is a check with the technique's own skill (Ninjutsu, Genjutsu, Taijutsu, Chakra Control or Fuinjutsu). Mentions of the Perform (Cha) skill keep their link: lists with Bluff and Diplomacy, Craft (visual art) and Knowledge (art), and "the Perform skill". The glossary has a matching "Perform check" entry.

### Page splits
`pipeline/split_pages.py` runs right after `export_site.py`. It moves a class the PDF printed straight after another one onto its own page. So far that's the Grand Scholar advanced class, which Portfolio of Prestige I prints on page 8 after the Berserker. The script renames the moved anchors and repoints any links to them.

### Chakra natures (builder)
The Chakra panel has a primary elemental affinity (prefilled from the race's Elemental Affinity) and toggles for other natures. It shows the affinity's Learn bonus, energy resistance and weakness by level from the Elemental Chakra Nature table, and the checklist flags elemental techniques (Katon, Suiton, Raiton, Doton, Fuuton, Hyouton, Mokuton) whose nature isn't marked.

### Printing the character sheet
Printing from the builder puts the character onto the book's own two-page Character Record Sheet. `site/cs1.jpg` and `site/cs2.jpg` are the sheet pages taken unchanged from the PDF (pages 1112–1113). `pipeline/print_sheet.js` and `print_sheet.css` place each value at its box or line, in pixels of the 1162×1639 image. The on-screen builder is unchanged. Loads come from the MSRD Carrying Capacity table.

### Advanced Bloodline options
`pipeline/bloodline_list.py` adds a table of all 20 bloodlines to the Advanced Bloodline feat page, each linked to its own page. Run it after `class_kind.py`.
