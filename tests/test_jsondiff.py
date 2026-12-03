import unittest

from src.jsondiff import Difference, JsonDiffer, format_difference


class JsonDifferTests(unittest.TestCase):
    def test_identical_documents_have_no_differences(self):
        differ = JsonDiffer()
        self.assertEqual(differ.diff({"a": 1}, {"a": 1}), [])

    def test_nested_value_change(self):
        differ = JsonDiffer()
        result = differ.diff({"user": {"name": "ana", "age": 30}}, {"user": {"name": "ana", "age": 31}})
        self.assertEqual(result, [Difference("$.user.age", "changed", 30, 31)])

    def test_missing_and_extra_keys(self):
        differ = JsonDiffer()
        result = differ.diff({"a": 1, "b": 2}, {"a": 1, "c": 3})
        self.assertEqual([(item.path, item.kind) for item in result], [("$.b", "removed"), ("$.c", "added")])

    def test_list_extra_items(self):
        differ = JsonDiffer()
        result = differ.diff({"items": [1, 2]}, {"items": [1, 2, 3]})
        self.assertEqual(result, [Difference("$.items[2]", "added", None, 3)])

    def test_ignore_keys_at_any_depth(self):
        differ = JsonDiffer(["ts"])
        left = {"ts": 1, "user": {"ts": 2, "name": "ana"}}
        right = {"ts": 9, "user": {"ts": 8, "name": "ana"}}
        self.assertEqual(differ.diff(left, right), [])

    def test_type_change(self):
        differ = JsonDiffer()
        result = differ.diff({"a": 1}, {"a": "1"})
        self.assertEqual(result, [Difference("$.a", "type_changed", 1, "1")])

    def test_format_difference_for_change(self):
        item = Difference("$.count", "changed", 1, 2)
        self.assertEqual(format_difference(item), "$.count: changed 1 -> 2")


if __name__ == "__main__":
    unittest.main()
