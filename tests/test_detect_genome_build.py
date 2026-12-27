"""The build detector's lengths must match the shipped hg19ToHg38 chain.

Run: python3 tests/test_detect_genome_build.py
"""
import gzip
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bin"))

from detect_genome_build import KNOWN_BUILDS  # noqa: E402

CHROMS = [str(n) for n in range(1, 23)] + ["X", "Y"]


def chain_lengths():
    """Chromosome lengths of both builds, read from the chain headers."""
    lengths = {"hg19": {}, "hg38": {}}
    with gzip.open(ROOT / "chains" / "hg19ToHg38.over.chain.gz", "rt") as chain:
        for line in chain:
            if not line.startswith("chain "):
                continue
            f = line.split()
            source, target = f[2], f[7]
            if source != target or source[3:] not in CHROMS:
                continue
            lengths["hg19"][source[3:]] = int(f[3])
            lengths["hg38"][target[3:]] = int(f[8])
    return lengths


class KnownBuildLengths(unittest.TestCase):
    def test_hg19_and_hg38_match_the_chain(self):
        expected = chain_lengths()
        for build in ("hg19", "hg38"):
            self.assertEqual(set(expected[build]), set(CHROMS))
            for chrom in CHROMS:
                with self.subTest(build=build, chrom=chrom):
                    self.assertEqual(KNOWN_BUILDS[build].get(chrom), expected[build][chrom])


if __name__ == "__main__":
    unittest.main()
