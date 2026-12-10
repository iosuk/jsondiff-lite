# jsondiff-lite

A small JSON structure differ I built while learning dataclasses and recursive walking. It compares two JSON files and prints the paths where objects, arrays, or values differ.

```sh
python -m src.jsondiff a.json b.json --ignore-keys ts updated_at
```

Identical files exit 0, structural differences exit 1, and unreadable input exits 2.

Run the tests with `python -m unittest discover -s tests`.
