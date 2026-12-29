#!/usr/bin/env bash
# Full run of b37 input to hg38 on synthetic data: no chain given, mitochondrion included.
# Needs nextflow, docker, bcftools and python3.
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
cd "$work"

python3 - <<'PY'
import random

rng = random.Random(1)
mito = "".join(rng.choice("ACGT") for _ in range(16569))
chr22 = 50818468

with open("synthetic_GRCh38.fa", "w") as fasta:
    fasta.write(">chr22\n" + "A" * chr22 + "\n>chrM\n" + mito + "\n")
with open("synthetic_GRCh38.fa.fai", "w") as fai:
    fai.write(f"chr22\t{chr22}\t7\t{chr22}\t{chr22 + 1}\n")
    fai.write(f"chrM\t16569\t{7 + chr22 + 1 + 6}\t16569\t16570\n")
with open("synthetic_GRCh38.dict", "w") as seq_dict:
    seq_dict.write(f"@HD\tVN:1.6\n@SQ\tSN:chr22\tLN:{chr22}\n@SQ\tSN:chrM\tLN:16569\n")

with open("synthetic_b37.vcf", "w") as vcf:
    vcf.write("##fileformat=VCFv4.2\n")
    for name, length in [("1", 249250621), ("2", 243199373), ("22", 51304566), ("MT", 16569)]:
        vcf.write(f"##contig=<ID={name},length={length}>\n")
    vcf.write('##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">\n')
    vcf.write("#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n")
    vcf.write("22\t20000000\t.\tA\tG\t.\t.\t.\tGT\t0/1\n")
    for pos in (100, 5000, 16000):
        ref = mito[pos - 1]
        alt = "C" if ref == "A" else "A"
        vcf.write(f"MT\t{pos}\t.\t{ref}\t{alt}\t.\t.\t.\tGT\t1/1\n")
PY

# The input handler opens --input by its path, so the container has to see this folder.
printf 'docker.runOptions = "-u %s:%s -v %s:%s"\n' "$(id -u)" "$(id -g)" "$work" "$work" > mount.config

nextflow run "$repo/main.nf" -profile docker -c mount.config \
    --input "$work/synthetic_b37.vcf" \
    --source_build b37 \
    --chain_files_dir "$repo/chains" \
    --target_fasta "$work/synthetic_GRCh38.fa" \
    --validate_output false \
    --outdir "$work/results"

output=$(ls "$work"/results/final/*.hg38.vcf.gz)
actual=$(bcftools query -f '%CHROM %POS\n' "$output")
echo "$actual"

expected_mito=$'chrM 100\nchrM 5000\nchrM 16000'
[[ "$(grep '^chrM ' <<<"$actual")" == "$expected_mito" ]] || { echo "FAIL: mitochondrial records"; exit 1; }
[[ "$(grep -c '^chr22 ' <<<"$actual")" == 1 ]] || { echo "FAIL: chr22 record"; exit 1; }
[[ "$(wc -l <<<"$actual" | tr -d ' ')" == 4 ]] || { echo "FAIL: record count"; exit 1; }
echo "PASS: b37 input lifted to hg38, mitochondrion included"
