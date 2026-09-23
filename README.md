# csv2json-cli

csv2json-cli reads a CSV file with a header row and prints a JSON array. Header names become object keys, and every data row becomes one object.

It uses only the Python standard library, so there is nothing to install beyond Python 3.11 or newer.

```sh
python -m csv2json rows.csv --out rows.json
```

Run the tests with `python -m unittest discover -s tests`.
