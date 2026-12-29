"""The VCF path comes from the user and must never be run by a shell."""
import gzip
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import check_input  # noqa: E402


def test_file_name_is_not_run_by_a_shell(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    name = "s';touch ran;'.vcf.gz"
    with gzip.open(tmp_path / name, "wt") as handle:
        handle.write("##fileformat=VCFv4.2\n")
    ok, error = check_input.check_gzip_integrity(name, "s")
    assert ok, error
    assert not (tmp_path / "ran").exists()
