from utils.cleaner import clean_output


def test_anime_banned_removed():
    text = "Here is the rewritten prompt: anime woman, soft daylight, realistic skin"
    out = clean_output(text, ["anime", "cartoon"])
    assert "anime" not in out.lower()
    assert "cartoon" not in out.lower()


def test_dedupes_words():
    text = "woman woman with blue blue hair"
    out = clean_output(text, [])
    assert out == "woman with blue hair"
