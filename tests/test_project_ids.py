"""Tests of the list-item id allocator (the next id, several ids at once) and of the resource key.

Responsibilities:
  - Check that the next id follows the largest taken number among the ids of the schema's form (at most nine digits); an
    implementation id carries its work key
  - Check that ids assigned to several items keep the given ones, and the key derived from a resource's name

Design principles:
  - JSON data of a record reduced to the lists the allocator reads

This module does NOT:
  - Check the id patterns or uniqueness of the records (test_project_schema owns that)
"""

import pytest

from literature_evidence_map.project import project_ids as ids


def test_next_id_is_one_more_than_the_largest_taken_number_of_the_prefix() -> None:
    assert ids.next_id("relations", ["r2", "r10", "l99", f"r1{'0' * 9}"]) == "r11"  # ten digits are no id of the schema
    assert ids.next_id("work_links", []) == "l1"


def test_an_implementation_id_carries_the_work_key() -> None:
    assert ids.next_id("implementations", ["B2", "2021_Beta-i4", "2021_Beta-i9x"], owner="2021_Beta") == "2021_Beta-i5"  # the others of no such form
    assert ids.next_id("implementations", ["2020_Alpha-i7"], owner="2021_Beta") == "2021_Beta-i1"


def test_assigned_ids_keep_the_given_ones_and_avoid_them_the_stored_and_each_other() -> None:
    record = {"relations": [{"id": "r1"}, {"id": "r3"}]}
    assert ids.assign_ids(record, "relations", [None, "r5", None, "r1"]) == ["r6", "r5", "r7", "r1"]
    assert ids.assign_ids({}, "implementations", [None, None], owner="2021_Beta") == ["2021_Beta-i1", "2021_Beta-i2"]


def test_a_resource_key_is_the_lower_case_ascii_words_of_the_name_cut_at_a_word() -> None:
    assert ids.resource_key("Ölsand-Messung (Set_2)") == "oelsand-messung-set-2"
    assert ids.resource_key("Recordings " * 9) == "-".join(["recordings"] * 5)  # 54 characters; a sixth word passes 60
    with pytest.raises(ValueError, match="'東京' has no ASCII letter or digit for a resource key"):
        ids.resource_key("東京")


def test_a_list_without_ids_and_an_implementation_id_without_its_work_are_refused() -> None:
    with pytest.raises(ValueError, match="not a list with ids"):
        ids.next_id("claims", [])
    with pytest.raises(ValueError, match="needs the key of its work"):
        ids.next_id("implementations", [])


def test_an_exhausted_list_is_refused() -> None:
    with pytest.raises(ValueError, match="ids of relations are exhausted: r999999999"):
        ids.next_id("relations", ["r999999999"])
