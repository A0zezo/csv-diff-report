import pytest

from csvdiff import CSVError, diff, read_rows, render

OLD = """id,name,price,stock
1,widget,10.00,5
2,gadget,20.00,3
3,doohickey,7.50,0
"""

NEW = """id,name,price,stock
1,widget,12.00,5
3,doohickey,7.50,0
4,newthing,3.25,9
"""


def test_added_removed_and_unchanged():
    report = diff(OLD, NEW)
    assert [row["id"] for row in report["added"]] == ["4"]
    assert [row["id"] for row in report["removed"]] == ["2"]
    assert report["unchanged"] == 1          # doohickey is untouched


def test_changed_fields_are_field_level():
    report = diff(OLD, NEW)
    assert len(report["changed"]) == 1
    entry = report["changed"][0]
    assert entry["key"] == "1"
    assert entry["fields"] == {"price": ("10.00", "12.00")}


def test_row_order_does_not_matter():
    shuffled = """id,name,price,stock
3,doohickey,7.50,0
2,gadget,20.00,3
1,widget,10.00,5
"""
    report = diff(OLD, shuffled)
    assert report["added"] == [] and report["removed"] == [] and report["changed"] == []
    assert report["unchanged"] == 3


def test_render_mentions_every_change():
    text = render(diff(OLD, NEW))
    assert "added: 1" in text and "removed: 1" in text and "changed: 1" in text
    assert "+ 4" in text and "- 2" in text and "~ 1" in text
    assert "price: '10.00' -> '12.00'" in text


def test_read_rows_validation():
    with pytest.raises(CSVError):
        read_rows("a,b\n1,2\n", key="id")
    with pytest.raises(CSVError):
        read_rows("id,name\n1,a\n1,b\n", key="id")
    with pytest.raises(CSVError):
        read_rows("id,name\n,a\n", key="id")
    with pytest.raises(TypeError):
        read_rows(42, key="id")
    assert read_rows("id,name\n1,a\n", key="id") == {"1": {"id": "1", "name": "a"}}


def test_identical_files():
    report = diff(OLD, OLD)
    assert report == {"added": [], "removed": [], "changed": [], "unchanged": 3}


def test_empty_files():
    report = diff("id,name\n", "id,name\n1,a\n")
    assert len(report["added"]) == 1 and report["unchanged"] == 0
