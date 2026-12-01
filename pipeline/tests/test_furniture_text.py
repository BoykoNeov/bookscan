"""Tests for pipeline.furniture_text — real text the layout called a page number.

Fixture texts are real OCR readings from the 2026-12-01 census of the owner's
documents (docs/data/pagenumber_census_20261201/). A tiny set lexicon stands in
for the Hunspell dictionaries so the test needs no download.
"""

from __future__ import annotations

from pipeline import furniture_text as FX
from pipeline.page_model import Block, BlockType, Word

LEX = {"eng": {"coins", "history", "eastern", "exchange", "currency", "finance",
               "jinn"},
       "deu": {"erlag", "wünschen", "ihnen", "diesem"}}


def _blk(text: str, btype: BlockType = BlockType.PAGE_NUMBER, bid: int = 0) -> Block:
    words = [Word(text=t, bbox={"x": 10 * i, "y": 0, "w": 8, "h": 20},
                  conf=90.0, block_id=bid) for i, t in enumerate(text.split())]
    return Block(id=bid, type=btype, bbox={"x": 0, "y": 0, "w": 100, "h": 20},
                 reading_order=bid, words=words)


def _run(*blocks: Block, lex=LEX, p=None):
    out, notes = FX.retype_prose_page_numbers(list(blocks), lex, p)
    return [b.type for b in out], notes


def test_coin_footnote_is_retyped_footnote():
    types, notes = _run(_blk("Gullberg, Clopmarked Coins — #1 History, (56)."))
    assert types == [BlockType.FOOTNOTE]
    assert notes[0].retyped and notes[0].dict_words == ["coins", "history"]


def test_foreword_sign_off_in_german_counts_against_any_dictionary():
    types, _ = _run(_blk("Wir wünschen Ihnen mit diesem Führerwerk"))
    assert types == [BlockType.FOOTNOTE]


def test_furniture_stays_page_number():
    for text in ("156", "www.alpinverlag.at", "pr ME wen. alpinverlag at",
                 "Lim JINN", "alpiny erlag at", "", "Wwww.alpinverlag .at 4A"):
        types, _ = _run(_blk(text))
        assert types == [BlockType.PAGE_NUMBER], text


def test_one_dictionary_word_is_not_enough():
    types, notes = _run(_blk("Lim JINN 157"))
    assert types == [BlockType.PAGE_NUMBER] and notes[0].dict_words == ["jinn"]


def test_short_tokens_do_not_count():
    # "and" is 3 letters: below min_len 4 even if a dictionary had it.
    types, _ = _run(_blk("and and Coins"), lex={"eng": {"and", "coins"}})
    assert types == [BlockType.PAGE_NUMBER]


def test_headers_and_other_types_untouched():
    types, notes = _run(_blk("Coins History Finance", BlockType.HEADER),
                        _blk("Coins History Finance", BlockType.PARAGRAPH, 1))
    assert types == [BlockType.HEADER, BlockType.PARAGRAPH] and notes == []


def test_inert_without_dictionaries_and_when_disabled():
    b = _blk("Spalding, Eastern Exchange Currency and Finance")
    assert _run(b, lex={})[0] == [BlockType.PAGE_NUMBER]
    assert _run(b, p={"enabled": False})[0] == [BlockType.PAGE_NUMBER]


def test_only_type_changes():
    b = _blk("Eastern Exchange Currency")
    before = [w.model_dump() for w in b.words], b.bbox.model_dump(), b.reading_order
    _run(b)
    assert ([w.model_dump() for w in b.words], b.bbox.model_dump(),
            b.reading_order) == before
