from app.detector import analyze


def test_emptyish():
    r = analyze("Hi.")
    assert r.word_count < 5
    assert "short" in " ".join(r.notes).lower() or r.confidence.lower().startswith("very low")


def test_ai_sample():
    text = (
        "In today's fast-paced digital landscape, it is important to note that "
        "artificial intelligence continues to play a crucial role. By leveraging "
        "cutting-edge solutions and robust frameworks, teams can unlock the potential "
        "of data. This paradigm shift empowers organizations to navigate the complexities "
        "of modern markets. In conclusion, embracing holistic approaches is a testament "
        "to forward-thinking leadership."
    )
    r = analyze(text)
    assert r.overall_score >= 60, f"expected >=60, got {r.overall_score}"
    assert r.word_count > 40


def test_ai_sample_strong():
    text = (
        "In today's fast-paced digital landscape, it is important to note that "
        "artificial intelligence continues to play a crucial role in transforming "
        "industries. By leveraging cutting-edge algorithms and robust frameworks, "
        "organizations can unlock the potential of data-driven decision making. "
        "This paradigm shift empowers teams to navigate the complexities of modern "
        "markets with seamless efficiency. Moving forward, leaders must embrace "
        "holistic approaches that foster synergy and innovation. In conclusion, "
        "embracing these solutions is a testament to forward-thinking leadership "
        "that prioritizes sustainable growth."
    )
    r = analyze(text)
    assert r.overall_score >= 68, f"expected >=68, got {r.overall_score}"
    assert "AI" in r.label or "Possibly" in r.label


def test_humanish_sample():
    text = (
        "I walked to the store yesterday because we ran out of milk. "
        "The cashier was new and kept apologizing for the slow line. "
        "Outside it started raining hard, so I waited under the awning "
        "with two other people who also didn't bring umbrellas. "
        "One of them told a story about his dog eating a whole pizza. "
        "I laughed harder than I should have."
    )
    r = analyze(text)
    assert r.overall_score < 50, f"expected <50, got {r.overall_score}"


def test_human_story():
    text = (
        "She found the old key in the bottom of the drawer, the one that used "
        "to open the garden shed. The metal was cold and a little rusty. "
        "When she tried it, the lock clicked open on the second try. Inside, "
        "the air smelled like dust and dried leaves. A single glove lay on the "
        "workbench, as if someone had left in a hurry years ago."
    )
    r = analyze(text)
    assert r.overall_score < 48, f"expected <48, got {r.overall_score}"
