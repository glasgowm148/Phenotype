import socket
import tempfile

import pytest
from phenotype.storage import PhenotypeStore

from examples.one_record import run_demo


def test_one_record_demo_is_offline_and_disposable(tmp_path, monkeypatch):
    def unexpected_io(*args, **kwargs):
        pytest.fail("The demo tried to access the network or load existing records")

    monkeypatch.setattr(socket.socket, "connect", unexpected_io)
    monkeypatch.setattr(socket.socket, "connect_ex", unexpected_io)
    monkeypatch.setattr(socket, "getaddrinfo", unexpected_io)
    monkeypatch.setattr(PhenotypeStore, "seed_from_legacy_files", unexpected_io)
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))

    assert run_demo().splitlines() == [
        "Imported 1 row from one-record.tsv",
        "Found demo001 at 1:123",
        "demo001 | (A;G) | heterozygous | Fictional example",
    ]
    assert list(tmp_path.iterdir()) == []
