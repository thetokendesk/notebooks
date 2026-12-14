# Kestrine Cold Brew launch

Open `site/index.html` with the `site/images/` folder beside it. The page contains its styles, artwork and form code. It needs no build or internet access to view.

## Waitlist

The brief supplied no signup service, so I included two ways to use the same forms.

- **Offline or static hosting.** Each signup stays in that browser’s local storage under `kestrine.coldBrew.waitlist`. The page tells visitors this as they type and after saving. Clearing browser data removes these entries. They do not sync to Kestrine or between devices.
- **Shared collection.** The optional `waitlist.py` serves the page and handles `POST /waitlist`. It saves the email address and first signup time in UTC to `.waitlist/signups.sqlite3`, outside the public site. Both forms accept one email, check its format and prevent duplicate entries.

Run `python3 waitlist.py` from this folder for a local demonstration on port 8000. For a shared launch, serve `waitlist:application` at the root of an HTTPS site with a persistent, private, writable `.waitlist/` directory. The application enables shared collection when it serves the page. Use `python3 waitlist.py --export` to write the shared list as CSV to standard output.

The page is for the period before Thursday, April 15, 2027. No deployment, email delivery or checkout integration was supplied. The checkout will need to apply the 20% discount and free shipping to each waitlisted customer’s first 12-pack.

## Design choices

- The product, launch date, offer and first signup share the opening screen. On phones the cans come first. The closing signup follows café and online prices.
- I isolated the cans and ice from `brand/photos/cold-brew-cans.jpg` and blended their shadows and reflections into Crema. The other photos show the Southside roastery and Downtown café. The Chattanooga seal, tasting notes and coffee branches are original line drawings.
- I used the supplied light and dark logo treatments, Georgia Bold and Avenir Next with system fallbacks. Rust highlights the signup action. A lighter tint of Crema gives the button label about 4.7 to 1 contrast. Roast on Crema measures about 13.6 to 1.
- The shop address appears as text so visitors can read it offline. The price, date and offer come from `inputs/launch-brief.md`.

## Build and checks

`python3 build_page.py` regenerates the page from the brief, brand materials and sources in `src/`. It uses Pillow and NumPy from the provided toolbox.

`node check_page.mjs site/index.html` checks both forms, links, tap sizes, image loading, local resources and overflow at 1440 and 390 px. It uses the installed `playtest` Chromium runner because launching Chromium directly through Playwright was blocked here. I also checked widths from 320 to 1920 px and inspected both full-page images from `preview site/index.html`.

I confirmed that saved entries survive a page reload in Chromium. I tested shared collection offline with a temporary database, simulated a failed request and retry in Chromium, and checked duplicate handling and CSV export. No customer data or live service was used.
