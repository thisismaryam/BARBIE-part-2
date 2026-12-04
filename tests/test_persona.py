"""FRIDAY's persona tests (the Week 4 add-on): its system prompt comes from friday/persona.md and goes first.

    python -m pytest

Put this file in your tests folder, next to test_chat.py. It fails until TODOs 5 and 9 are done
(Week 4 deck 5, Reading and writing files, and the weekend step m3-rules).
"""
from friday.chat import load_persona, make_request


def test_persona_md_is_yours():
    text = load_persona()
    assert text.strip(), "TODO 5 in friday/chat.py: load_persona() should return the text of friday/persona.md, but it returned nothing."
    assert "TODO" not in text, "TODO 9 in friday/persona.md: replace the starter's lines with FRIDAY's own system prompt: its tone, three rules and the one thing it must refuse."
    assert len(text) >= 100, f"TODO 9: friday/persona.md is only {len(text)} characters. Say who FRIDAY is, its three rules and what it must refuse."


def test_the_system_prompt_goes_first():
    history = [{"role": "user", "content": "Hi"}]
    messages = make_request(history)["messages"]
    assert messages[0] == {"role": "system", "content": load_persona()}, (
        f"TODO 5 in friday/chat.py: the first message sent should be the system prompt from persona.md, but it was {messages[0]!r}.")
    assert messages[1:] == history, f"TODO 5: the history should follow the system message, in order, but the messages were {messages!r}."
