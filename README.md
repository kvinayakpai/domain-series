# Why Domain Matters

A blog series on why domain knowledge matters to data and AI work, in 24 short posts on one synthetic Indian supermarket, Store 014. An opener; three stories (the shelf, the truck, the money), each followed by one post per KPI it touches (eighteen in all: what the KPI measures, what it said at Store 014, why it missed, how to catch it, and the rule to give an AI agent); and a finale that puts the KPIs on one map. Every claim links to its evidence: a Store 014 number to the analysis that computed it, a real-world fact to its source. The stories ship with demo scenarios, downloadable records, slide decks, captioned videos and technical companions with SQL, Python and a notebook.

Live site: https://kvinayakpai.github.io/domain-series/

## Published posts mirror LinkedIn

Posts that are published on LinkedIn carry the LinkedIn article's title, date and text exactly as published (29 November 2026): the opener (`why-domain`) and `every-kpi-has-a-blind-spot`, `02` to `17`, `214` to `219`. `tests/e2e/linkedin.spec.ts` compares each page with the text in `tests/fixtures/linkedin.json`. The six ontology posts are text only. Posts `18` onwards in Season 1, and Season 2's other posts, are still drafts of the site's own.

## Layout

- `src/content/posts/`: one file per post (`.mdx` when the post uses figure components, `.md` otherwise). Front matter holds the title, the "record says" and "what actually happened" lines, the post's part (`start`, `shelf`, `truck`, `money`, `together`), the KPI id for a KPI post, dates and draft status. `order` sets reading order: 0, then 10s, 20s, 30s and 40s by part. `src/lib/series.ts` names the parts; a KPI post's rule for an agent comes from `src/lib/kpis.ts`.
- `src/content/companions/`: technical companions, one per post that has one, served at `/<post>/technical/` and linked from the post's header. Front matter names the post and the notebook.
- `src/pages/`: home (the posts by part), one route per post (`[slug]/index.astro`) and per companion (`[slug]/technical.astro`), the demo, the downloadable records (`data/`), RSS (`rss.xml`). The sitemap is generated at build time.
- `scripts/analysis/`: the data work behind the retail post. `retail.py` reads the downloadable records with DuckDB and pandas and writes `src/data/retail-ai.json`: the data tests, the gap detector, the unconstrained forecast, availability five ways and the scripted assistant, each scored against the answer key. `make_retail_notebook.py` builds `public/notebooks/retail.ipynb` from the same steps.
- `src/components/`: the retail, logistics and payments demos and the post figures. Figures are static SVG with a table view, so they read without JavaScript. The demos' logic lives in `src/lib/` (`demo-kit.ts` holds what they share).
- `src/styles/global.css`: design tokens. Blue monospace is what a system records, serif ink is what happened, yellow marks the gap.
- `public/og/`: link-preview images, rendered by `npm run og` from the post front matter.
- `tests/e2e/`: Playwright tests run on desktop and mobile in CI before every deploy.

## Media

- `public/media/<post>-short.mp4` (1080x1920, about a minute) and `<post>-walkthrough.mp4` (1920x1080, about two minutes), for each published post: captioned, no narration, rendered from the built site by `npm run video` (`scripts/video/render.py`, needs Python Playwright and ffmpeg; `npm run video -- logistics` renders one post). Captions read their numbers from the world data. `.srt` files sit beside them.
- `public/media/<post>-slides.pdf`: each post's deck as a PDF. The editable decks are Slides artifacts; their files live in `decks/<post>/project/` (`deck.json` and one HTML file per slide, with speaker notes). The logistics and payments slides are generated from the world data by `scripts/decks/make_<post>.py`; the retail slides were written by hand. `npm run decks` regenerates them, lints every slide against the Slides format and checks the layout; `npm run decks -- --pdf` also reprints the PDFs. Publish changed slide files to the deck's artifact afterwards.

## Data

Demo data comes from the India grocery world in the Domain Explorer project (`synthetic-data/india_grocery/`, seed 42). A small, static slice is exported into this repo, so the site has no runtime dependency on Domain Explorer: `src/data/retail.json`, `logistics.json` and `payments.json` drive the demos and figures, and `public/data/india-grocery/` holds the June records offered for download. To refresh it, run this from the Domain Explorer repo:

    python synthetic-data/india_grocery/export_blog.py --out ../domain-series

`src/data/retail-ai.json` is computed from the downloadable records, not exported: after a re-export, run `npm run analysis` (needs the core Python packages: `pip install -e .`). It rewrites the JSON, rebuilds the notebook, runs it on the local records and fails if the notebook's numbers disagree with the JSON.

The Playwright suite checks the numbers quoted in each post against the exported data, so a re-export that changes the story fails the build until the prose is updated. The videos and the decks are not checked this way: their captions and slides are generated from the same data, but if the story numbers change, re-render the videos with `npm run video` and regenerate the decks and their PDFs.

## Season 2: Ontology is all about domain knowledge

Season 1 found eighteen KPIs that were computed correctly and still missed what happened, and every fix was a piece of domain knowledge. Season 2 writes that knowledge down as one ontology of Store 014 and shows how it solves each Season 1 problem. It has sixteen short posts: three to start (what an ontology is, why it matters for AI now, and the full ontology on one page), a technical detour through the same ontology in open standards, ten that take the Season 1 problems in retail, logistics and payments, one on what a machine (NVIDIA's open-source Auto-Ontology) drafts from Store 014's tables, with a real run on GitHub's machine (`auto-ontology-demo/`), and one on how to start. There is no fixed template: a post has pictures only where they help. It is published ahead of the Oil & Gas season, which became Season 3.

- The ontology is `src/data/ontology.json`: 22 things, the links between them, 12 rules (each with the Season 1 KPIs it solves) and the records that look at the world or copy another record. The full-ontology post lists the rules from it (`src/components/figures/OntologyRules.astro`), so the post and the map cannot drift.
- The map: `node scripts/images/ontology-map.mjs [out.png] [--highlight=id,...]` draws the whole ontology at 2400x1950 (`public/images/store-014-ontology/map.png` by default). `--highlight` lights up the part a problem post is about, for example `--highlight=stock,place,stock-change,receiving,demand,sale,lost-sale,records` for "Stock has a place". It fails if boxes or labels overlap. A dense picture opens at full size with `<Picture zoom ... />`.
- Posts are numbered from 201 (`src/content/posts/201-*.mdx`). Their parts are `on-start`, `on-detour`, `on-retail`, `on-logistics`, `on-payments` and `on-together`. The plan for all sixteen posts, with the KPIs and rules each one covers, is in `src/lib/ontology.ts`, so the header line ("Ontology · Retail: 1 of 4") and the season page are right before every post is out.
- A post about a Season 1 problem has record and reality lines; the opening posts have neither (both fields are optional), and their link previews show the description instead.
- `/ontology/` lists the sixteen posts by part, with the Season 1 KPIs each problem post solves, linking the ones that are out and marking the rest "Coming soon". Home points to it ahead of Season 3. The four addresses of the season's first plan redirect to the new posts (`astro.config.mjs`).
- Chart pictures: `scripts/images/ontology-cards.mjs`, rendered by `render.mjs`. A card can name the pictures it needs (`only: ['summary']`). Link previews: `npm run og -- <slugs>`.
- Store 014 numbers come from the same data as Season 1. Outside facts are quoted from the sources listed at the end of each post.
- Tests: `tests/e2e/ontology.spec.ts` checks the season page, the header lines, the pictures, the narrator line, that the rules on the page match the ontology and cover all eighteen Season 1 KPIs, and pins the Store 014 numbers the posts quote. Posts 6 to 15 must quote their rules word for word from the ontology, and every number they give must appear in the Season 1 posts they draw on (listed in the test's `DRAWS_ON`), the KPI list or the detour's tool output.
- The ontology in open standards (the technical detour), in `public/data/ontology/`. Rebuild and recheck everything with `npm run ontology`, after `pip install -e ".[ontology]"` (see `pyproject.toml`) (Owlready2 runs the HermiT reasoner, so it needs Java):
  - `scripts/ontology/build.mjs` writes `store-014.ttl` (OWL in Turtle, from `ontology.json`: classes, properties, keys, SKOS code lists, the twelve rules and the records in PROV-O) and `store-014-june.ttl` (Season 1's three incidents as a small knowledge graph, from the Season 1 data). `store-014-shapes.ttl` holds the rules as SHACL Core shapes, written by hand.
  - `scripts/ontology/check.py` writes JSON-LD, RDF/XML and N-Triples with rdflib and reads each back, validates the June graph with pySHACL (and writes the report), runs owlrl and HermiT, asks three SPARQL questions of Oxigraph (`store-014-queries.rq`), writes the pyLODE documentation page, and writes `store-014-graph.html`, the ontology as an interactive network graph drawn by vis-network (filled from the template `scripts/ontology/graph.html`, with vis-network inlined from `node_modules`). Its results go to `src/data/ontology-check.json`, which the post and its tests read. Outputs are stable from run to run.
  - `scripts/ontology/check.mjs` runs the same shapes in JavaScript (N3.js and rdf-validate-shacl) and fails unless it finds exactly the violations pySHACL found.
  - `scripts/ontology/screenshot.mjs` takes the post's two pictures: the "Case" class on the pyLODE page, and the network graph (`network-graph.png`).

## Season 3: Oil & Gas

Season 3 asks the same question of an oil field and a refinery: Field 014 (sixteen wells on electric submersible pumps in western India), the 140 km pipeline and tank T-104, and Refinery 014 on India's west coast, simulated through March 2026. It follows the Store 014 rules: one KPI per post, three pictures per post, prose links only to outside 2026 sources, numbers pinned by tests. It has 23 posts: a start post, eighteen KPI posts (six from the well, five from the pipe and ship, seven from the refinery) and four linking posts.

- Posts are numbered from 101 (`src/content/posts/101-*.mdx` to `123-*.mdx`). Their parts are `og-start`, `well`, `pipe`, `refinery` and `og-together`; `src/lib/series.ts` maps each part to its season, and paging stays within a season. The eighteen KPIs, in reading order, and the rule for each are in `src/lib/oil-gas.ts`; `/oil-and-gas/kpis.yaml` publishes them.
- `/oil-and-gas/` lists the season's posts and all 35 record files. Home points to it.
- The records, all standard library with fixed seeds, in this order:
  - `scripts/oil-gas/generate.py` (seed 14): `src/data/oil-gas/field-014.json` and `public/data/field-014/`, the fiscal meter, well tests, production allocation, pump data, the event log and the answer key.
  - `scripts/oil-gas/well.py` (seed 1402): `well-kpis.json` and the plan, loss log, monthly totals, pump history, costs and backlog for KPIs 2 to 6.
  - `scripts/oil-gas/pipe.py` (seed 1407): `pipe-014.json` and `public/data/pipe-014/`, the dispatch and receipt meters, loss and gain, provings, T-104, the gas balance, methane and the vessel log.
  - `scripts/oil-gas/refinery.py` (seed 1412): `refinery-014.json` and `public/data/refinery-014/`, crude runs, the plan, prices, products, the hydrocracker and VGO tank, energy, pump trips, the turnaround and process safety.
  - `scripts/oil-gas/linking.py`: `linking.json` and `public/data/field-014/agent-forty-marches.csv`, the scripted production agent's forty simulated Marches, each KPI rule replayed on March, the eleven joins and how many days sooner each join shows a problem.
- The linking posts use `OgReplay`, `OgJoinTable` and `OgRecordMap` from `src/components/figures/`, all reading `linking.json`.
- Pictures: `scripts/images/oil-gas-cards.mjs`, rendered by the same `render.mjs` (`npm run build && node scripts/images/render.mjs <slugs>`). Link previews: `npm run og -- <slugs>`.
- Tests: `tests/e2e/oil-gas.spec.ts` checks the season page, the post shape, the rule and the start and production posts; `oil-gas-well.spec.ts`, `oil-gas-pipe.spec.ts`, `oil-gas-refinery.spec.ts` and `oil-gas-linking.spec.ts` pin every number the other posts quote to the JSON.

## Develop

    npm install
    npm run dev          # local server
    npm run build        # static build into dist/
    npm run og           # re-render link-preview images
    npm run analysis     # recompute src/data/retail-ai.json and rebuild and check the retail notebook
    npm run test:e2e     # build first; runs the Playwright suite against the built site
    npm run video        # build first; re-renders the captioned videos
    npm run decks        # regenerates and checks the slide decks (add -- --pdf to reprint the PDFs)
