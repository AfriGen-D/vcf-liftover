#!/usr/bin/env bash
# Decide which contig name the mitochondrion must carry into an hg38 liftover.
#
# Two different reference sequences are both called "mitochondrion":
#   rCRS      (16569 bp) b37 "MT", UCSC hg19 "chrMT". Same sequence as hg38 chrM.
#   NC_001807 (16571 bp) UCSC hg19 "chrM". Positions differ, needs the hg19 chain.
# rCRS records are renamed to chrMT, which add_rcrs_chain.sh maps 1:1 onto hg38 chrM.
#
# Usage: mito_mapping.sh <vcf> <base_mapping> <source_build> <out_mapping>
set -euo pipefail

vcf=$1 base=$2 source_build=$3 out=$4

header=$(bcftools view -h "$vcf")
chroms=$(bcftools query -f '%CHROM\n' "$vcf" | sort -u)

cp "$base" "$out"

for name in $(grep -E '^(chr)?(M|MT)$' <<<"$chroms" || true); do
    length=$(grep -E "^##contig=<(.*,)?ID=${name}[,>]" <<<"$header" \
        | sed -nE 's/.*[<,]length=([0-9]+).*/\1/p' | head -n 1 || true)
    case "$length" in
        16569) sequence=rCRS ;;
        16571) sequence=NC_001807 ;;
        "")
            if [[ "$name" == *MT || "$source_build" =~ ^([bB]37|GRCh37)$ ]]; then
                sequence=rCRS
            else
                sequence=NC_001807
                echo "WARNING: contig '$name' has no length in the VCF header; assuming UCSC hg19 chrM (NC_001807, 16571 bp). If it is rCRS (16569 bp), add the contig length or name it MT." >&2
            fi
            ;;
        *)
            echo "ERROR: mitochondrial contig '$name' is $length bp. Only rCRS (16569 bp) and UCSC hg19 chrM (16571 bp) can be lifted to hg38. Remove these records or lift them separately." >&2
            exit 1
            ;;
    esac

    if [[ "$sequence" == rCRS ]]; then
        target=chrMT
    else
        target=chrM
    fi

    awk -v name="$name" '$1 != name && !/^#/' "$out" > "$out.tmp"
    mv "$out.tmp" "$out"
    if [[ "$name" != "$target" ]]; then
        printf '%s\t%s\n' "$name" "$target" >> "$out"
    fi
    echo "Mitochondrial contig '$name' treated as $sequence" >&2
done
