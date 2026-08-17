import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from secretscan.diff_parser import parse_added_lines


SAMPLE_DIFF = """diff --git a/config.py b/config.py
index e69de29..4b825dc 100644
--- a/config.py
+++ b/config.py
@@ -1,0 +2,3 @@
+import os
+API_KEY = "AKIAIOSFODNN7EXAMPLE"
+DEBUG = True
"""


def test_parses_added_lines_with_correct_file_and_content():
    added = parse_added_lines(SAMPLE_DIFF)
    contents = [a.content for a in added]
    assert 'API_KEY = "AKIAIOSFODNN7EXAMPLE"' in contents
    assert all(a.file_path == "config.py" for a in added)


def test_line_numbers_increment_correctly():
    added = parse_added_lines(SAMPLE_DIFF)
    line_numbers = [a.line_number for a in added]
    assert line_numbers == [2, 3, 4]


def test_ignores_removed_lines():
    diff_with_removal = """diff --git a/f.py b/f.py
--- a/f.py
+++ b/f.py
@@ -1,2 +1,1 @@
-old_line = 1
+new_line = 1
"""
    added = parse_added_lines(diff_with_removal)
    contents = [a.content for a in added]
    assert "old_line = 1" not in contents
    assert "new_line = 1" in contents


def test_empty_diff_returns_empty_list():
    assert parse_added_lines("") == []
