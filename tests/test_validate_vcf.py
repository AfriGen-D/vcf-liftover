"""Validation must fail on broken records and must not report checks it did
not run. The container it runs in has no bcftools."""
import gzip
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "validate_vcf.py"
HEADER = "##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"


def run(tmp_path, body, path_env="/usr/bin:/bin"):
    vcf = tmp_path / "s.vcf.gz"
    with gzip.open(vcf, "wt") as handle:
        handle.write(HEADER + body)
    (tmp_path / "s.vcf.gz.tbi").write_bytes(b"x")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--sample-id", "s", "--vcf", str(vcf),
         "--index", f"{vcf}.tbi", "--output", str(tmp_path / "report.txt")],
        env={"PATH": path_env}, capture_output=True, text=True,
    )
    return result.returncode, (tmp_path / "report.txt").read_text()


def test_good_file_passes_and_counts_records(tmp_path):
    code, report = run(tmp_path, "chr1\t100\t.\tA\tG\t.\t.\t.\nchr1\t200\t.\tC\tT\t.\t.\t.\n")
    assert code == 0
    assert "Variant count: 2" in report


def test_truncated_record_fails(tmp_path):
    code, report = run(tmp_path, "chr1\t100\t.\tA\tG\t.\t.\t.\nchr1\t2")
    assert code == 1
    assert "VALIDATION FAILED" in report


def test_truncated_gzip_stream_fails(tmp_path):
    body = "".join(f"chr1\t{i}\t.\tA\tG\t.\t.\t.\n" for i in range(1, 5000))
    run(tmp_path, body)
    vcf = tmp_path / "s.vcf.gz"
    vcf.write_bytes(vcf.read_bytes()[:-200])
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--sample-id", "s", "--vcf", str(vcf),
         "--index", f"{vcf}.tbi", "--output", str(tmp_path / "report.txt")],
        env={"PATH": "/usr/bin:/bin"}, capture_output=True, text=True,
    )
    assert result.returncode == 1


def test_region_query_is_not_reported_as_passed_without_bcftools(tmp_path):
    _, report = run(tmp_path, "chr1\t100\t.\tA\tG\t.\t.\t.\n")
    assert "Index allows region queries" not in report


def test_file_name_is_not_run_by_a_shell(tmp_path):
    tools = tmp_path / "tools"
    tools.mkdir()
    fake = tools / "bcftools"
    fake.write_text("#!/bin/sh\nexit 0\n")
    fake.chmod(0o755)
    vcf = tmp_path / "s';touch ran;'.vcf.gz"
    with gzip.open(vcf, "wt") as handle:
        handle.write(HEADER + "chr1\t100\t.\tA\tG\t.\t.\t.\n")
    (tmp_path / f"{vcf.name}.tbi").write_bytes(b"x")
    subprocess.run(
        [sys.executable, str(SCRIPT), "--sample-id", "s", "--vcf", vcf.name,
         "--index", f"{vcf.name}.tbi", "--output", "report.txt"],
        cwd=tmp_path, env={"PATH": f"{tools}:/usr/bin:/bin"}, capture_output=True,
    )
    assert not (tmp_path / "ran").exists()
