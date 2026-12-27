# Parameters Reference

Every parameter the pipeline reads. Defaults are the ones in `nextflow.config`.

## Input and output

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--input` | required | A VCF, VCF.gz or BCF file; a comma-separated list; a quoted wildcard; or a CSV with `sample_id,vcf_path` columns |
| `--outdir` | `./results` | Output directory |
| `--split_by_chr` | `false` | Also write one VCF per chromosome to `per_chromosome/` |
| `--validate_output` | `true` | Check every record of the output (the web form sets `false`) |

## Builds and reference files

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--source_build` | `hg19` | Build of the input |
| `--target_build` | `hg38` | Build to convert to |
| `--chain_file` | from the build pair | Chain file, if you want one other than the registered file |
| `--target_fasta` | from `--target_build` | Target reference, with `.fai` and `.dict` beside it |
| `--chain_files_dir` | `/mnt/impute-storage/apps/references/chain_files` | Where registered chain files are looked up |
| `--fasta_files_dir` | `/mnt/impute-storage/apps/references/human` | Where registered references are looked up |
| `--chr_mapping` | generated | Tab-separated `old new` chromosome names |

The two directory defaults belong to the AfriGen-D deployment. Elsewhere, set
`--chain_file` and `--target_fasta`, or point the directories at your own files.

Registered build pairs: `hg17->hg18`, `hg17->hg19`, `hg18->hg19`, `hg18->hg38`,
`hg19->hg18`, `hg19->hg38`, `hg38->hg19`, `b37->hg38`, `GRCh37->hg38`. The two
b37 pairs use the `hg19ToHg38` chain, with `1` renamed to `chr1` first. References
are registered for `hg18`, `hg19` and `hg38`.

## Liftover behaviour

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--liftover_tool` | `picard` | `picard` or `crossmap` (legacy) |
| `--check_build_compatibility` | `true` | Stop when the input build does not match the chain file |
| `--fix_mismatched_ref` | `false` | Run `bcftools +fixref` before liftover; needs `--source_fasta` |
| `--source_fasta` | none | Reference of the source build |

## Resource limits

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--max_cpus` | `16` | Upper limit on CPUs per task |
| `--max_memory` | `128.GB` | Upper limit on memory per task |
| `--max_time` | `240.h` | Upper limit on time per task |

Per-process resources are set in a config file with `withName` or `withLabel`,
not on the command line.

## Other

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--singularity_cache_dir` | `~/.singularity` | Image cache for the `singularity` profile |
| `--scratch_dir` | `/tmp` | Scratch directory |
| `--help` | `false` | Print usage and exit |
