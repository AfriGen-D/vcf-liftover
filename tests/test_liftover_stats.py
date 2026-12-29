"""The summary report must count samples from both liftover pathways."""
import csv
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "generate_liftover_stats.py"


def run_stats(workdir):
    subprocess.run(
        [sys.executable, str(SCRIPT), "--source-build", "hg19", "--target-build", "hg38",
         "--chain-file", "c.chain.gz", "--target-fasta", "t.fa", "--outdir", "out"],
        cwd=workdir, check=True, capture_output=True,
    )
    with open(workdir / "sample_summary.csv") as handle:
        return {row["sample_id"]: row for row in csv.DictReader(handle)}


def test_picard_log_counts_reach_the_summary(tmp_path):
    (tmp_path / "s1.picard.log").write_text(
        "Lifted variants: 90\nRejected variants: 10\nREF/ALT swapped variants: 3\n"
    )
    row = run_stats(tmp_path)["s1"]
    assert (row["input_variants"], row["output_variants"], row["unmapped_variants"]) == ("100", "90", "10")
    assert row["success_rate"] == "90.00"


def test_crossmap_log_counts_reach_the_summary(tmp_path):
    (tmp_path / "s2.crossmap.log").write_text("Total entries: 50\nFailed to map: 5\n")
    row = run_stats(tmp_path)["s2"]
    assert (row["input_variants"], row["output_variants"]) == ("50", "45")
