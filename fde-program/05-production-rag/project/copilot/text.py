"""Small text tools: words, word stems, numbers, and Meridian's own vocabulary."""
from __future__ import annotations

import functools
import json
import re
import unicodedata
from pathlib import Path

STOP = set("""a about an and any are as at be been being but by can could did do does for from get gets got had has have he her him his
how i if in into is it its itself just let long many may me might more much my need needs no not of off on one or our out own please
she should so some such tell than that the their them then there these they this those to up us was we were what when where which
who whom why will with within would yes you your
ask asks asked customer customers person people lady man somebody someone something anything everything everybody hello hi thanks
know knows want wants wanted now still also again really never ever since time times take takes""".split())
SMALL_NUMBERS = {w: str(n) for n, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())} | {"fifteen": "15", "twenty": "20", "thirty": "30"}


def tidy(text: str) -> str:
    """One way to write each character, and no invisible ones: attackers hide words with those."""
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return re.sub(r"(?<=\d),(?=\d)", "", text)  # 25,000 -> 25000


@functools.lru_cache(maxsize=20_000)
def stem(word: str) -> str:
    """Cut the ending, so that return, returns, returned and returning become the same word. Rough, but good enough here."""
    if word.isdigit() or len(word) <= 3:
        return word
    for ending, instead in (("ies", "y"), ("ied", "y"), ("ations", ""), ("ation", ""), ("ing", ""), ("ed", ""), ("es", ""), ("s", ""), ("ly", ""), ("al", "")):
        if word.endswith(ending) and len(word) - len(ending) >= 3 and not (ending == "s" and word.endswith("ss")):
            word = word[: -len(ending)] + instead
            break
    if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "lsz":
        word = word[:-1]  # shipped -> shipp -> ship
    return word[:-1] if word.endswith("e") and len(word) > 3 else word


def words(text: str) -> list[str]:
    """The words that carry meaning, as stems, in order."""
    found = re.findall(r"[a-z]+|\d+", tidy(text).lower().replace("₹", " "))
    return [stem(w) for w in found if w not in STOP]


class Glossary:
    """What customers say -> what the policies say. Written by the support team; an engineer cannot guess this list."""
    FILLERS = {"it", "them", "this", "that", "these", "him", "her"}  # "send it back" is still "send back"

    def __init__(self, pairs: dict[str, str]) -> None:
        longest_first = sorted(pairs, key=lambda said: -len(said.split()))
        self.pairs = [([stem(w) for w in said.split()], pairs[said]) for said in longest_first]

    @classmethod
    def load(cls, folder: Path) -> Glossary:
        file = folder / "glossary.json"
        return cls(json.loads(file.read_text(encoding="utf-8")) if file.exists() else {})

    def _ends(self, stems: list[str], start: int, phrase: list[str]) -> int | None:
        """Where the phrase ends if it starts here. Compares stems, so "sending back" matches "send back"."""
        i = start
        for n, wanted in enumerate(phrase):
            if n and i < len(stems) and stems[i] in self.FILLERS:
                i += 1
            if i >= len(stems) or stems[i] != wanted:
                return None
            i += 1
        return i

    def translate(self, question: str) -> str:
        found = re.findall(r"[a-z]+|\d+|[^\w\s]", tidy(question).lower())
        stems, out, i = [stem(w) for w in found], [], 0
        while i < len(found):
            meaning, end = next(((m, e) for phrase, m in self.pairs if (e := self._ends(stems, i, phrase))), (found[i], i + 1))
            out.append(meaning)
            i = end
        return " ".join(out)


def numbers(text: str) -> set[str]:
    """Every number in a text, however it is written: "₹25,000" and "25000", "two" and "2"."""
    text = tidy(text).lower()
    return set(re.findall(r"\d+(?:\.\d+)?", text)) | {SMALL_NUMBERS[w] for w in re.findall(r"[a-z]+", text) if w in SMALL_NUMBERS}
