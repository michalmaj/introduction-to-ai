"""The frozen course texts: cleaning, the files, and the train/test split."""

from introai.language.texts import (
    TEXTS_DIR,
    course_sentences,
    extract_course_text,
    split,
    write_course_text,
)

README = """\
# Title of the lesson

[Polski](README.pl.md) | English

A first sentence with *stars* and _underscores_ here. A question, maybe? Yes!

Short one.

```python
print("code is dropped")
```

$$
x = 1
$$

| a table | row |
|---|---|
> a quote line that is long enough to keep
![an image](x.png)
<!-- generated:x -->

Inline $x^2$ maths and `code` and (a remark in parentheses) go away now.
"""


def fake_tree(root):
    lesson = root / "modules" / "01_x" / "01_y"
    lesson.mkdir(parents=True)
    (lesson / "README.md").write_text(README, encoding="utf-8")
    (lesson / "README.pl.md").write_text("Zdanie po polsku ma pięć słów.\n", encoding="utf-8")
    (root / "modules" / "01_x" / "README.md").write_text("Module page is not a lesson.\n")


def test_extract_follows_the_cleaning_rules(tmp_path):
    fake_tree(tmp_path)
    assert extract_course_text(tmp_path, "en") == [
        "A first sentence with stars and underscores here.",
        "A question, maybe?",
        "Inline maths and and go away now.",
    ]
    assert extract_course_text(tmp_path, "pl") == ["Zdanie po polsku ma pięć słów."]


def test_write_course_text_has_a_header(tmp_path):
    fake_tree(tmp_path)
    path = tmp_path / "course_en.txt"
    write_course_text(tmp_path, "en", "abc1234", path)
    lines = path.read_text(encoding="utf-8").splitlines()
    header = [line for line in lines if line.startswith("#")]
    assert any("abc1234" in line for line in header)
    assert any("CC BY-SA 4.0" in line for line in header)
    assert lines[len(header) :] == extract_course_text(tmp_path, "en")


def test_course_files_exist_with_their_header():
    for language in ("pl", "en"):
        lines = (TEXTS_DIR / f"course_{language}.txt").read_text(encoding="utf-8").splitlines()
        assert lines[0].startswith("#") and any("CC BY-SA 4.0" in line for line in lines[:10])
        sentences = course_sentences(language)
        assert len(sentences) > 5000
        assert all(len(s) >= 4 for s in sentences)


def test_split_is_deterministic():
    sentences = [[str(i)] for i in range(100)]
    train, test = split(sentences)
    assert (len(train), len(test)) == (90, 10)
    assert split(sentences) == (train, test)
    assert sorted(train + test) == sorted(sentences)
    assert split(sentences, test_share=0.2, seed=1)[1] != test
