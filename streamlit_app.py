"""FindIt on Streamlit Community Cloud."""
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from app import connect, find_matches, save_report
from dialogue import FIELDS, PROMPTS, advance

st.set_page_config(page_title="FindIt · Campus Lost & Found", page_icon="📍", layout="wide")
voice = components.declare_component("findit_voice", path=str(Path(__file__).parent / "voice_component"))
ss = st.session_state

def restart():
    ss.draft = {}
    ss.language = {"English / Hinglish": "en", "Hindi": "hi"}[ss.get("language_choice", "English / Hinglish")]
    ss.messages = [("assistant", PROMPTS[ss.language][0])]
    ss.phase = "collect"
    ss.saved_id = None

def add(role, message):
    ss.messages.append((role, message))

def submit(text):
    text = text.strip()[:500]
    if not text:
        return
    add("user", text)
    if ss.phase == "confirm":
        add("assistant", "Use Save report to confirm, or start a new conversation.")
        return
    if ss.phase == "done":
        add("assistant", "Start a new conversation to create another report.")
        return
    ss.draft, ss.language = advance(ss.draft, text, ss.language)
    missing = next((i for i, key in enumerate(FIELDS) if not ss.draft.get(key)), None)
    if missing is None:
        ss.phase = "confirm"
        add("assistant", {"en": "Please review your report below.", "hi": "कृपया अपनी रिपोर्ट जाँचें।", "hing": "Apni report review karein."}[ss.language])
    else:
        add("assistant", PROMPTS[ss.language][missing] if missing else
            {"en": "Please choose Lost or Found.", "hi": "खोया या मिला चुनें।", "hing": "Lost ya Found choose karein."}[ss.language])

if "messages" not in ss:
    restart()

st.markdown("""<style>
.block-container{padding-top:2rem;max-width:1150px}
.findit-hero{background:#245447;color:white;padding:26px 30px;border-radius:18px;margin-bottom:18px}
.findit-hero small{color:#f1c783;letter-spacing:2px;font-weight:700}
.findit-hero h1{margin:4px 0;color:white;font-size:2.7rem}
.findit-hero p{margin:0;color:#e1eee4}
</style>
<div class="findit-hero"><small>CAMPUS LOST &amp; FOUND</small><h1>FindIt Assistant</h1>
<p>Tell us what happened. Create a report and discover possible matches.</p></div>""", unsafe_allow_html=True)

with st.sidebar:
    st.title("📍 FindIt")
    page = st.radio("Workspace", ["Voice assistant", "Reports", "Find matches"])
    st.selectbox("Conversation language", ["English / Hinglish", "Hindi"], key="language_choice")
    if st.button("New conversation"):
        restart()
        st.rerun()
    read_aloud = st.checkbox("Read replies aloud")
    st.caption("Local database storage on Streamlit Cloud may reset when the app restarts.")

with connect() as db:
    records = [dict(row) for row in db.execute("SELECT * FROM reports ORDER BY id DESC")]

if page == "Voice assistant":
    chat, overview = st.columns([2.4, 1], gap="large")
    with overview:
        st.subheader("Report overview")
        st.metric("Lost reports", sum(r["kind"] == "lost" for r in records))
        st.metric("Found reports", sum(r["kind"] == "found" for r in records))
        st.markdown("**How it works**")
        st.markdown("1. Describe the item.\n2. Share location and date.\n3. Review and save.\n4. Check possible matches.")
    with chat:
        st.subheader("Voice conversation")
        for role, message in ss.messages:
            with st.chat_message(role):
                st.write(message)
        if ss.phase == "collect" and not ss.draft:
            a, b = st.columns(2)
            if a.button("I lost something"):
                submit("Lost")
                st.rerun()
            if b.button("I found something"):
                submit("Found")
                st.rerun()
        if ss.phase == "confirm":
            st.json(ss.draft)
            if st.button("Save report", type="primary"):
                saved = save_report(ss.draft)
                ss.saved_id = saved["id"]
                ss.phase = "done"
                add("assistant", "✓ Report saved. Open Find matches to see possible matches.")
                st.rerun()
        if ss.phase == "done":
            if st.button("Start another report"):
                restart()
                st.rerun()
        event = voice(speak=ss.messages[-1][1] if read_aloud and ss.messages[-1][0] == "assistant" else "",
                      speech_id=len(ss.messages), language=ss.language, key="voice", default=None)
        if event and event.get("id") != ss.get("last_voice_id"):
            ss.last_voice_id = event["id"]
            submit(event["text"])
            st.rerun()
        if prompt := st.chat_input("Type your reply…"):
            submit(prompt)
            st.rerun()

elif page == "Reports":
    st.subheader("Reports dashboard")
    query = st.text_input("Search item, description or location").casefold()
    kind = st.selectbox("Report type", ["All", "Lost", "Found"])
    filtered = [r for r in records if (kind == "All" or r["kind"] == kind.lower())
                and query in " ".join(str(r[k]) for k in ("item", "description", "location")).casefold()]
    if not filtered:
        st.info("No reports to show.")
    for r in filtered:
        with st.container(border=True):
            st.markdown(f"**#{r['id']} · {r['kind'].title()} · {r['item']}**")
            st.write(r["description"])
            st.caption(f"{r['location']} · {r['date']}")
else:
    st.subheader("Find possible matches")
    if not records:
        st.info("Create a report first.")
    else:
        lookup = {r["id"]: r for r in records}
        chosen = st.selectbox("Select a report", list(lookup),
                              format_func=lambda i: f"#{i} · {lookup[i]['kind']} · {lookup[i]['item']}")
        with connect() as db:
            matches = find_matches(db, chosen) or []
        if not matches:
            st.info("No possible matches yet.")
        for r in matches:
            with st.container(border=True):
                st.markdown(f"**#{r['id']} · {r['kind'].title()} · {r['item']}**")
                st.write(r["description"])
                st.caption(f"{r['location']} · {r['date']}")
        st.caption("Matches are suggestions. Verify identifying details with the campus office.")
