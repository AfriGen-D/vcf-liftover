#!/usr/bin/env bash
# Copy a chain file and add one identity record: chrMT (rCRS) -> chrM (hg38).
# Usage: add_rcrs_chain.sh <chain[.gz]> <out.chain.gz>
set -euo pipefail

{
    gzip -cdf "$1"
    printf 'chain 16569 chrMT 16569 + 0 16569 chrM 16569 + 0 16569 999999999\n16569\n\n'
} | gzip -n > "$2"
