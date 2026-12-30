# FindIt — Campus Lost & Found Assistant

A browser-based voice and text assistant that collects lost and found reports, saves them in SQLite, and suggests possible matches.

## Streamlit version

Run locally with

```sh
pip install -r requirements.txt
streamlit run streamlit_app.py
```

For Streamlit Community Cloud, select this repository, branch `main`, and entry point `streamlit_app.py`. The custom voice component uses browser speech recognition and synthesis where available. Microphone support depends on browser and iframe permissions. Text chat remains available.

SQLite on Community Cloud is temporary and may reset when the app restarts or is redeployed. Use a hosted database for durable campus-wide records. Avoid entering personal contact information in the demo.

## Run locally

Install Python 3.10 or newer. From this folder run

```sh
python app.py
```

Open [FindIt](http://127.0.0.1:5000) in Chrome or Edge. No package installation is required. The database is created as `findit.sqlite3` on first use.

## Try the flow

1. Choose Lost or Found, or type a sentence such as “I lost my black wallet.”
2. Answer the questions about the item, description, location and date.
3. Review the summary and confirm to save.
4. Open Reports to search the saved records. Use Find matches to compare a report against reports of the opposite type.
5. Create a second report for a wallet to see a possible match.

For voice input, select a language, allow microphone access, and select Start speaking. The transcript appears in the input box for review before sending. Enable Read replies for spoken responses. English, Hindi and common Hinglish phrases are supported by the rule-based flow. Speech recognition availability and processing depend on the browser and its speech service. Typed input works without a microphone.

## How it works

- HTML, CSS and JavaScript provide the interface and conversation state.
- Web Speech recognition and synthesis provide voice input and output where supported.
- A small Python HTTP server stores reports in SQLite.
- Matching compares item words, including a small set of Hindi/English aliases, and ranks matches using location overlap. Results are suggestions and need human verification.

This is a local demonstration. Reports are shared with anyone using the same running instance. Avoid entering contact details or sensitive information. The server is intended for local use and is not configured for public hosting.

## Automated checks

```sh
python -m unittest -v
node --check static/app.js
```

The Python tests use a temporary database and exercise report creation, matching, validation and the home page. The JavaScript syntax check requires Node.js.

## Real-user test

Invite another student to try the app with their permission. Ask them to create a lost report, then a found report and locate the match. Observe without guiding them at first. Ask permission before recording their voice or screen. Use fictional item details and avoid collecting personal information.

Record the actual results in `TEST_SESSION.md`, including any confusion and the changes you make afterward. A real participant session remains to be completed.

## Demo outline

Show a lost report, confirm it, create a matching found report, then open Find matches. Explain the rule-based conversation and the trade-off of keeping the project free of paid APIs. For shared campus deployment, future work includes a hosted database, moderation, privacy controls and optional notifications.
