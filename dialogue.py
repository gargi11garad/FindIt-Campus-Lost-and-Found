"""Rule-based FindIt conversation, shared by the Streamlit interface."""
import re

PROMPTS = {
    "en": ["Hi! Did you lose something or find something?", "What item was it?",
           "Can you describe it, including its color or distinguishing features?",
           "Where was it last seen or found?", "When did this happen?"],
    "hi": ["नमस्ते! आपकी कोई चीज़ खोई है या आपको कुछ मिला है?", "कौन सी चीज़ थी?",
           "उसका रंग और पहचान बताइए।", "वह कहाँ खोई या मिली?", "यह कब हुआ?"],
    "hing": ["Hi! Aapka kuch lost hua hai ya aapko kuch mila hai?", "Kaunsi item thi?",
             "Uska color aur pehchaan bataiye.", "Kahan lost ya found hua?", "Kab hua tha?"],
}
FIELDS = ("kind", "item", "description", "location", "date")


def language_for(text, current="en"):
    if re.search(r"[\u0900-\u097f]", text):
        return "hi"
    if re.search(r"\b(mujhe|mera|meri|mere|kahan|kal|aaj|mila|mili|khoya|khoyi|hua|thi|hai|haan|nahi)\b", text, re.I):
        return "hing"
    return current


def advance(draft, text, language="en"):
    """Return a new draft and the language after a reply. Caller handles confirmation."""
    draft = dict(draft)
    text = text.strip()[:500]
    language = language_for(text, language)
    if not text:
        return draft, language
    field = next((key for key in FIELDS if not draft.get(key)), None)
    if field == "kind":
        lost = bool(re.search(r"\b(lost|lose|khoya|khoyi|gaya|gayi)\b|खोया|खोई|खो गया|खो गई|खो दिया", text, re.I))
        found = bool(re.search(r"\b(found|find|mila|mili|paya|payi)\b|मिला|मिली|पाया", text, re.I))
        if lost != found:
            draft["kind"] = "lost" if lost else "found"
            item = re.search(r"\b(?:lost|found)\s+(?:(?:my|a|an|the)\s+)?(.+)", text, re.I)
            if item:
                draft["item"] = item.group(1).rstrip(".!?")
    elif field:
        draft[field] = text
    return draft, language
