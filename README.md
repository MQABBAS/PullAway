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
