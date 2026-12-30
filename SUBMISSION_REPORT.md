# FindIt — submission report

## Shareable links

- Live demo — [FindIt Campus Assistant](https://findit-campus-assistant.streamlit.app/)
- Code and configuration — [GitHub repository](https://github.com/gargi11garad/FindIt-Campus-Lost-and-Found)

## Short submission note

**Who it is for and why** — FindIt is for students and campus lost-and-found desks. I chose this use case because a student can describe a missing item in a conversation and turn that information into a searchable report.

**What broke and what I did** — Flask was unavailable locally and the package download failed, so I used Python’s built-in HTTP server for the local version. A Windows test also exposed an open SQLite connection during cleanup. I changed the connection handling to close it explicitly. Streamlit initially blocked deployment because the account had reached its private-app limit. After the repository was made public, deployment succeeded.

**What another person said or did** — A real student test has not been completed or documented yet. The assistant demonstrated a fictional wallet report in the browser and automated tests passed. This does not establish what a student experienced. Add their actual observations here after a test.

**One more week** — I would add durable hosted storage, a campus review workflow and opt-in notifications. I would also test speech recognition with students using English, Hindi and Hinglish.

**Tools and AI systems** — I used ChatGPT/Codex to help build and test the project. The app uses Python, Streamlit, SQLite, HTML and JavaScript. Browser speech recognition and speech synthesis provide optional voice features. The conversation is rule-based and does not call a paid LLM API. GitHub and Streamlit Community Cloud host the code and app.

## Prompt and solution reference

### Build brief

Build a campus lost-and-found assistant that accepts voice or text, asks for the item, description, location and date, saves lost and found reports, and lets students search for possible matches. Support English, Hindi and Hinglish. Keep the flow simple and provide a dashboard.

**Solution** — The Streamlit entry point is `streamlit_app.py`. The rule-based flow is in `dialogue.py`, report storage and matching are in `app.py`, and the voice component is in `voice_component/index.html`. Dependencies and theme settings are in `requirements.txt` and `.streamlit/config.toml`. The original local web interface remains in `static/`.

### Conversation prompts

| Step | English | Hindi | Hinglish |
| --- | --- | --- | --- |
| Start | Hi! Did you lose something or find something? | नमस्ते! आपकी कोई चीज़ खोई है या आपको कुछ मिला है? | Hi! Aapka kuch lost hua hai ya aapko kuch mila hai? |
| Item | What item was it? | कौन सी चीज़ थी? | Kaunsi item thi? |
| Description | Can you describe it, including its color or distinguishing features? | उसका रंग और पहचान बताइए। | Uska color aur pehchaan bataiye. |
| Location | Where was it last seen or found? | वह कहाँ खोई या मिली? | Kahan lost ya found hua? |
| Date | When did this happen? | यह कब हुआ? | Kab hua tha? |

**Solution** — The flow identifies lost or found intent, collects missing fields, and displays a summary for confirmation. Save report writes the record to SQLite. Find matches compares item words and ranks candidates using location overlap. Reports can be filtered in the dashboard.

### Example demo prompts and expected results

1. Enter “I lost my black wallet.” The assistant records the lost type and item.
2. Enter “Black leather wallet with a zipper”, “College library” and “Yesterday afternoon” as the follow-up replies.
3. Select **Save report** after reviewing the summary.
4. Start another conversation and enter “I found a wallet”, then the same description, location and date.
5. Open **Find matches** and select the lost report. The found wallet should appear as a possible match.

These are fictional demonstration inputs. They are not a real participant’s transcript.

### Real-person test prompts

Ask a willing student to create a lost report, create a found report, and find the match. Let them try without guidance first. With their permission, record what they did, where they hesitated and what they said. Record audio or screen footage only with their agreement.

- Participant pseudonym and date — pending
- What they did or said — pending
- Confusion or voice issues — pending
- Changes made after feedback — pending

## Limitations

Voice recognition depends on the browser and microphone permissions. Streamlit’s embedded voice component has not been verified with a real microphone. SQLite on Streamlit Cloud may reset on restart or redeployment. Matching is a suggestion and requires human verification. Do not enter sensitive personal details in the demo.
