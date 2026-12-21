"""Follow one fictional row through the upload, local search and detail endpoints."""

from pathlib import Path
from tempfile import TemporaryDirectory

from phenotype.app import create_app
from phenotype.models import SNPRecord

FIXTURE = Path(__file__).with_name("one-record.tsv")
MARKER = "demo001"


def run_demo() -> str:
    with TemporaryDirectory(prefix="phenotype-example-") as directory:
        root = Path(directory)
        app = create_app(
            database_path=root / "example.sqlite",
            genotypes_path=root / "genotypes.json",
            upload_dir=root / "uploads",
            export_dir=root / "exports",
            seed_legacy=False,
            warm_cache=False,
        )
        client = app.test_client()
        with FIXTURE.open("rb") as file:
            upload = client.post("/api/import", data={"genome": (file, FIXTURE.name)})
        if upload.status_code != 200 or upload.get_json()["imported"] != 1:
            raise RuntimeError("Expected one imported example row")

        # The label is invented locally. No annotation provider is needed.
        store = app.config["PHENOTYPE_STORE"]
        store.upsert_snps([SNPRecord(rsid=MARKER, description="Fictional example")])
        search = client.get("/api/variants", query_string={"search": MARKER})
        if search.status_code != 200 or search.get_json()["count"] != 1:
            raise RuntimeError("Expected one matching variant")
        row = search.get_json()["results"][0]
        response = client.get(f"/api/snps/{row['Name']}")
        if response.status_code != 200:
            raise RuntimeError("The detail endpoint could not find the example")
        detail = response.get_json()
        return (
            f"Imported {upload.get_json()['imported']} row from {FIXTURE.name}\n"
            f"Found {row['Name']} at {row['Chromosome']}:{row['Position']}\n"
            f"{detail['Name']} | {detail['Genotype']} | {row['VariantZygosity']} | {detail['Description']}"
        )


if __name__ == "__main__":
    print(run_demo())
