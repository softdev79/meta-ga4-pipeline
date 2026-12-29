import gzip
import json
import tracemalloc

import boto3
from moto import mock_aws

from conftest import FakeSource, customer
from meridian_ingest.export import export, sha256, upload


def test_export_is_complete_and_the_manifest_proves_it(tmp_path):
    source = FakeSource(customers=[customer(n) for n in range(1, 26)])
    manifest = export(source, "customers", tmp_path, batch_size=10)
    lines = gzip.open(tmp_path / "customers.ndjson.gz", "rt").read().splitlines()
    assert manifest["rows"] == len(lines) == 25
    assert manifest["sha256"] == sha256(tmp_path / "customers.ndjson.gz")
    assert json.loads(lines[0])["CUST_ID"] == 1
    assert not list(tmp_path.glob("*.partial"))


class Endless:
    """Makes rows on the fly, so the source itself uses no memory."""

    def __init__(self, total):
        self.total = total

    def stream(self, entity, after=0, size=1000):
        for start in range(0, self.total, size):
            yield [customer(n) for n in range(start + 1, min(start + size, self.total) + 1)]


def peak_mb(total, folder):
    tracemalloc.start()
    export(Endless(total), "customers", folder, batch_size=500)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak / 1_000_000


def test_ten_times_the_rows_does_not_need_ten_times_the_memory(tmp_path):
    small, large = peak_mb(2_000, tmp_path / "s"), peak_mb(20_000, tmp_path / "l")
    assert large < small * 1.5, f"{small:.2f} MB for 2k rows but {large:.2f} MB for 20k: something is collecting rows"


@mock_aws
def test_upload_sends_the_manifest_last(tmp_path):
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket="meridian-landing-test")
    export(FakeSource(customers=[customer(1)]), "customers", tmp_path)
    keys = upload(tmp_path, "customers", "meridian-landing-test", "2026-11-20", s3)
    assert keys == ["landing/customers/dt=2026-11-20/customers.ndjson.gz", "landing/customers/dt=2026-11-20/customers.manifest.json"]
    assert s3.list_objects_v2(Bucket="meridian-landing-test")["KeyCount"] == 2
