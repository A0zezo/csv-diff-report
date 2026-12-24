"""Diff two snapshots of a small product catalogue and print the report."""
from csvdiff import diff, render

OLD = """id,name,price,stock
1001,mechanical keyboard,89.00,12
1002,wireless mouse,25.50,40
1003,usb-c hub,35.00,0
1004,laptop stand,42.00,7
"""

NEW = """id,name,price,stock
1001,mechanical keyboard,89.00,9
1002,wireless mouse,27.00,40
1004,laptop stand,42.00,7
1005,monitor arm,64.00,15
"""

report = diff(OLD, NEW, key="id")
print(render(report))
print()
print("the changed rows, field by field:")
for entry in report["changed"]:
    for field, (before, after) in entry["fields"].items():
        print(f"  {entry['key']} {field}: {before!r} -> {after!r}")

print()
same_but_reordered = """id,name,price,stock
1004,laptop stand,42.00,7
1002,wireless mouse,25.50,40
1001,mechanical keyboard,89.00,12
1003,usb-c hub,35.00,0
"""
reordered = diff(OLD, same_but_reordered, key="id")
print(f"a reordered copy of the old file: added {len(reordered['added'])}, "
      f"removed {len(reordered['removed'])}, changed {len(reordered['changed'])}, "
      f"unchanged {reordered['unchanged']}")
