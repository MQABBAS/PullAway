# pullaway.co.uk

Two things live here:

- **Learner pages** (home page and everything under `/driving-lessons/`, `/driving-test-centres/`, the lesson-type pages and `/prices/`): book driving lessons across Greater Manchester. Bookings go to the DriveSQ admin, tagged `[WEB][PULLAWAY]` with `Source: PullAway SEO page`. No payment is taken.
- **`/for-schools/`**: the PullAway software page for driving schools (edited by hand).

## Changing the learner pages

Do not edit the generated `index.html` files. Edit the sources, then rebuild:

    python3 -B tools/build_learner_site.py

- `tools/gm_data.py`: boroughs, towns, roads, prices, phone and WhatsApp.
- `tools/data/dvsa_centres_gm.json`: DVSA pass rates (GOV.UK, Open Government Licence v3.0).
- `tools/data/outcodes.json`: wards and position of each postcode district.
- `tools/learn.tpl.js`: the booking form and animations. `assets/learn.css`: the design.

Rules: no invented reviews or statistics, prices match DriveSQ, Wigan is not covered, and every page ends with "Owned by DriveSQ".

## Testing

    python3 -m http.server 8766 &
    node tools/tests/learner_site.js

The test catches every request, so nothing reaches the real database.

## Page types (628 pages)

Home, 9 boroughs, 50 towns, 95 neighbourhoods, 77 postcode districts, 9 test-centre pages, 13 lesson types (including Urdu and Punjabi: the only other languages DriveSQ teaches in),
81 lesson-type-by-borough pages, 4 university pages, 33 guides plus the guides index, prices and terms.
Neighbourhoods, universities, the extra lesson types and the guides live in `tools/gm_more.py`.


The page plan, blueprint and accuracy rules are in [docs/SEO-SYSTEM.md](docs/SEO-SYSTEM.md).
