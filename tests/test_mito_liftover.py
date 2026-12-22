"""Mitochondrial handling for hg38 targets. All data here is synthetic. Needs bcftools."""
import gzip
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAPPING_SCRIPT = ROOT / "bin" / "mito_mapping.sh"
CHAIN_SCRIPT = ROOT / "bin" / "add_rcrs_chain.sh"


class MitoMappingTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def run_mapping(self, contigs, base="", source_build="hg19"):
        """contigs: list of (name, length or None), one record each."""
        lines = ["##fileformat=VCFv4.2"]
        lines += [f"##contig=<ID={n},length={l}>" for n, l in contigs if l]
        lines.append("#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO")
        lines += [f"{n}\t100\t.\tA\tG\t.\t.\t." for n, _ in contigs]
        (self.tmp / "in.vcf").write_text("\n".join(lines) + "\n")
        (self.tmp / "base.txt").write_text(base)
        result = subprocess.run(
            ["bash", str(MAPPING_SCRIPT), "in.vcf", "base.txt", source_build, "out.txt"],
            cwd=self.tmp, capture_output=True, text=True,
        )
        out = self.tmp / "out.txt"
        pairs = {}
        if out.exists():
            for line in out.read_text().splitlines():
                if line and not line.startswith("#"):
                    old, new = line.split("\t")
                    pairs[old] = new
        return result, pairs

    def test_b37_mt_goes_to_chrMT(self):
        result, pairs = self.run_mapping([("22", 51304566), ("MT", 16569)], base="22\tchr22\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(pairs, {"22": "chr22", "MT": "chrMT"})

    def test_user_mapping_to_chrM_is_overridden_for_rcrs(self):
        _, pairs = self.run_mapping([("MT", 16569)], base="MT\tchrM\n")
        self.assertEqual(pairs, {"MT": "chrMT"})

    def test_chrM_with_rcrs_length_goes_to_chrMT(self):
        _, pairs = self.run_mapping([("chrM", 16569)])
        self.assertEqual(pairs, {"chrM": "chrMT"})

    def test_ucsc_hg19_chrM_stays_on_the_hg19_chain(self):
        result, pairs = self.run_mapping([("chrM", 16571)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(pairs, {})

    def test_mt_without_length_is_rcrs(self):
        _, pairs = self.run_mapping([("MT", None)])
        self.assertEqual(pairs, {"MT": "chrMT"})

    def test_chrM_without_length_follows_source_build(self):
        hg19, pairs = self.run_mapping([("chrM", None)], source_build="hg19")
        self.assertEqual(pairs, {})
        self.assertIn("WARNING", hg19.stderr)
        _, pairs = self.run_mapping([("chrM", None)], source_build="b37")
        self.assertEqual(pairs, {"chrM": "chrMT"})

    def test_unknown_mito_length_stops_with_a_reason(self):
        result, _ = self.run_mapping([("MT", 16299)])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("16299", result.stderr)

    def test_no_mito_leaves_mapping_alone(self):
        _, pairs = self.run_mapping([("22", 51304566)], base="22\tchr22\n")
        self.assertEqual(pairs, {"22": "chr22"})

    def test_mapping_is_accepted_by_bcftools_rename(self):
        base = "# No chromosome renaming needed\n"
        result, pairs = self.run_mapping([("MT", 16569)], base=base)
        self.assertEqual(pairs, {"MT": "chrMT"}, result.stderr)
        renamed = subprocess.run(
            ["bcftools", "annotate", "--rename-chrs", "out.txt", "in.vcf"],
            cwd=self.tmp, capture_output=True, text=True, check=True,
        ).stdout
        self.assertIn("##contig=<ID=chrMT,length=16569>", renamed)
        self.assertIn("\nchrMT\t100\t", renamed)


class ChainTest(unittest.TestCase):
    def test_identity_record_is_appended(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.chain.gz"
            source = ROOT / "chains" / "hg19ToHg38.over.chain.gz"
            subprocess.run(["bash", str(CHAIN_SCRIPT), str(source), str(out)], check=True)
            with gzip.open(source, "rt") as handle:
                original = handle.read()
            with gzip.open(out, "rt") as handle:
                augmented = handle.read()
        self.assertTrue(augmented.startswith(original))
        self.assertEqual(
            augmented[len(original):],
            "chain 16569 chrMT 16569 + 0 16569 chrM 16569 + 0 16569 999999999\n16569\n\n",
        )


if __name__ == "__main__":
    unittest.main()
