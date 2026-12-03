# Kestrine Cold Brew launch notes

## The page

Open `site/index.html` directly to view the launch page offline. The phone layout puts the date, offer and signup link ahead of the can photograph. The tasting notes, roast details and two ways to buy follow in reading order.

The brief supplies the release date, flavor notes, prices and waitlist offer. The brand guide supplies the origins and roast for Hover House Blend. The photo treatment borrows from a printed coffee label. The steep-time seal uses the supplied 18-hour figure. Both photographs have smaller local versions for phone screens. Georgia and Avenir Next use the device’s installed fonts, with system fallbacks.

## Collecting signups

For a shared waitlist, run this command from the folder containing `site/`.

```sh
python3 site/serve.py
```

The Python service serves the page at `http://127.0.0.1:8000/` and collects emails in `kestrine-waitlist.sqlite3`, next to the `site/` folder. Each entry contains an email address and a UTC signup time. Repeated submissions of the same address, including changes in capitalization, keep the first entry. The form confirms signup after the database write succeeds.

The default address is for local use. The launch host can route the public page and `/api/waitlist` to this service. Use `--host` and `--port` to set the listener and `--database PATH` to choose persistent storage. To export the shared list for launch emails and offer fulfillment, run the following from the same folder.

```sh
sqlite3 -header -csv kestrine-waitlist.sqlite3 'SELECT email, joined_at FROM waitlist ORDER BY joined_at' > waitlist.csv
```

Opening the HTML file directly or serving it as ordinary static files uses an on-device waitlist. The form identifies this mode before submission and in the receipt. These entries stay in that browser’s local storage. Run the included service to collect registrations across visitors and devices.

## Checks

Reviewed the full-page `preview` screenshots at 1440 px and 390 px. Browser checks covered layouts from 320 to 1440 px, image loading, local resource paths, 44 px tap targets, anchor navigation, validation, confirmation and retry states. The HTTP handler and SQLite checks covered persistent storage, concurrent duplicates and native HTML form submissions.
