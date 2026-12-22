"""Relative input paths are relative to where the user launched the pipeline,
not to the task's work directory."""
import csv
import gzip
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "process_input.py"


@pytest.fixture
def dirs(tmp_path):
    launch = tmp_path / "launch"
    work = tmp_path / "work" / "ab" / "cd"
    (launch / "data").mkdir(parents=True)
    work.mkdir(parents=True)
    for name in ("a", "b"):
        with gzip.open(launch / "data" / f"{name}.vcf.gz", "wt") as handle:
            handle.write("##fileformat=VCFv4.2\n")
    return launch, work


def run(launch, work, value):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), value, "--launch-dir", str(launch), "-o", "out.csv"],
        cwd=work, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    with open(work / "out.csv") as handle:
        return {row["sample_id"]: row["vcf_path"] for row in csv.DictReader(handle)}


@pytest.mark.parametrize("value", ["data/a.vcf.gz,data/b.vcf.gz", "data/*.vcf.gz"])
def test_several_relative_files(dirs, value):
    launch, work = dirs
    assert run(launch, work, value) == {
        "a": str(launch / "data" / "a.vcf.gz"),
        "b": str(launch / "data" / "b.vcf.gz"),
    }


def test_single_relative_file(dirs):
    launch, work = dirs
    assert run(launch, work, "data/a.vcf.gz") == {"a": str(launch / "data" / "a.vcf.gz")}


def test_csv_rows_relative_to_launch_dir(dirs):
    launch, work = dirs
    sheet = launch / "samples.csv"
    sheet.write_text("sample_id,vcf_path\ns1,data/a.vcf.gz\n")
    assert run(launch, work, str(sheet)) == {"s1": str(launch / "data" / "a.vcf.gz")}
