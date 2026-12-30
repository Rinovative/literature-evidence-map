"""Tests of the numbers a statement names that none of its quotes holds.

Responsibilities:
  - Check the rounding of a quoted number to the decimals of the text (59 for 58.97, 0.996 for 0.9960, not the reverse)
  - Check that decimal comma and point and thousands separators are equal, also a no-break space or apostrophe group, that
    a decimal may lack its zero and that digits after a plain space count in both readings
  - Check that a quote alone is also read with a blank after the mark closed and a colon or middle dot as decimal point
  - Check what is no number of the text: whole numbers from 0 to 10, a number inside a word, identifier or hyphenated name,
    a sign and a percent sign, and that the others come back in the order of the text, each once, with quotes that may be missing

Design principles:
  - Invented sentences only; one representative case per rule of the module

This module does NOT:
  - Test the stored claims or the hints that use the result (test_project_update and test_outputs_status do)
"""

import pytest

from literature_evidence_map.evidence import evidence_numbers as numbers


@pytest.mark.parametrize(
    ("text", "quotes", "missing"),
    [
        ("It scores 59 points.", ["It scores 58.97 points."], []),  # a quoted number rounds to the text's decimals
        ("A ratio of 0.996.", ["ratio 0.9960"], []),
        ("A mean of 58.97.", ["a mean of 59"], ["58.97"]),  # the text may not be more exact than the quote
        ("About 1,000 images and 58,97 percent.", ["1000 images", "58.97 percent"], []),  # separators are equal
        ("A total of 1.234,5 cases.", ["1,234.5 cases"], []),
        ("A total of 12\N{NO-BREAK SPACE}500 cases.", ["12,500 cases"], []),  # a no-break space groups thousands
        ("A total of 1\N{RIGHT SINGLE QUOTATION MARK}234 cases.", ["1,234 cases"], []),  # so does an apostrophe
        ("A total of 12,500 cases.", ["12 500 cases"], []),  # a plain space may group them, in a quote and in the text
        ("A total of 12 500 cases.", ["12,500 cases"], []),
        ("Level 12 500 times.", ["level 12", "500 times"], []),  # or stand between two numbers
        ("Then 2020 300 more.", [], ["2020", "300"]),
        ("A ratio of 0.95.", ["a ratio of .95"], []),  # a decimal without its zero
        ("A ratio of .125.", ["a ratio of 125"], [".125"]),  # is no group of thousands
        ("Layers B12 and ResNet50 of v1.25 in 3D.", [], []),  # numbers inside a word or identifier are none
        ("WideNet-50 on ROADS-360 with 18 layers, not 34.", ["WideNet-18 has"], ["34"]),  # nor in a name, whose number a quote holds
        ("A total of 2,975 at 0.5 m and 12.3 K.", ["2, 975 images", "0. 5 m", "12:3 K"], []),  # marks as a PDF text prints them
        # a middle dot is a decimal point, in a power of ten a product, and groups no thousands
        ("An error of 32.3 after 2.1 s.", ["RMSE 32\N{MIDDLE DOT}3", "2\N{MIDDLE DOT}103 steps"], ["2.1"]),
        ("A length of 1234.5 mm.", ["1, 234\N{MIDDLE DOT}5 mm"], []),  # beside a blank after the other mark
        ("A total of 1234 steps.", ["1\N{MIDDLE DOT}234 mm"], ["1234"]),
        ("A total of 2, 975 images.", ["2,975 images"], ["975"]),  # which the text itself does not
        ("A rate of 3.5 GHz, 450 mm and 20 V.", ["3.50GHz over 450mm of B20V"], ["20"]),  # a unit may follow at once, no word precede
        ("It has 5 of 10 parts, and 11 more.", [], ["11"]),  # whole numbers up to 10 are skipped
        ("It gained +3.5 % and lost -12 %.", ["gain 3.5", "loss of 12"], []),  # signs and percent signs do not matter
        ("Epochs 45, 32, 45 and 7.", [None, "32 epochs"], ["45"]),  # in order, once each, a missing quote holds nothing
    ],
)
def test_the_numbers_no_quote_holds_come_back_in_text_order(text: str, quotes: list[str | None], missing: list[str]) -> None:
    assert numbers.missing_numbers(text, quotes) == missing
