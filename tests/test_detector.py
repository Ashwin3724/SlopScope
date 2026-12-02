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
    assert r.overall_score >= 55
    assert r.word_count > 40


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
    assert r.overall_score < 60
