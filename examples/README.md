# Follow one fictional record

The [input](one-record.tsv) contains a single invented identifier, `demo001`. The example uses a temporary SQLite database and a label written just for the demonstration. It has no medical meaning.

From the repository root, follow the [installation steps](../README.md#quick-start) and run the [example](one_record.py).

```sh
python examples/one_record.py
```

```text
Imported 1 row from one-record.tsv
Found demo001 at 1:123
demo001 | (A;G) | heterozygous | Fictional example
```

| Step | What the app does |
| --- | --- |
| Import | Flask receives the tab-separated row at `POST /api/import` and stores the original pair of letters. |
| Search | `GET /api/variants?search=demo001` finds the row by its identifier. |
| Display | `GET /api/snps/demo001` combines the imported pair with the local example label. |

The example calls the Flask routes in process. It opens no listening port. The [test](../tests/test_demo.py) blocks external connections and loading existing records, then checks the output and cleanup.
