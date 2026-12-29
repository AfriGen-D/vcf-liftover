/*
========================================================================================
    Mitochondrial handling for hg38 targets
========================================================================================
    See bin/mito_mapping.sh for why b37 MT and hg19 chrM are treated differently.
========================================================================================
*/

process MITO_MAPPING {
    tag "${sample_id}"
    label 'vcf_processing'

    input:
    tuple val(sample_id), path(vcf), path(chr_mapping)

    output:
    tuple val(sample_id), path(vcf), path("${sample_id}.mito_mapping.txt"), emit: mapping

    script:
    """
    mito_mapping.sh ${vcf} ${chr_mapping} ${params.source_build} ${sample_id}.mito_mapping.txt
    """
}

process ADD_RCRS_CHAIN {
    label 'vcf_processing'

    input:
    path chain_file

    output:
    path "augmented/*.gz", emit: chain

    script:
    def name = chain_file.name.replaceAll(/\.gz$/, '') + '.gz'
    """
    mkdir augmented
    add_rcrs_chain.sh ${chain_file} augmented/${name}
    """
}

process CHECK_CROSSMAP_MITO {
    tag "${sample_id}"
    label 'vcf_processing'
    errorStrategy 'terminate'

    input:
    tuple val(sample_id), path(vcf)

    output:
    tuple val(sample_id), path(vcf), emit: vcf

    script:
    """
    : > empty_mapping.txt
    mito_mapping.sh ${vcf} empty_mapping.txt ${params.source_build} mito.txt
    if grep -q 'chrMT' mito.txt; then
        echo "ERROR: ${sample_id} has rCRS (16569 bp) mitochondrial records, which CrossMap cannot lift correctly with this chain. Run with --liftover_tool picard, or remove the mitochondrial records." >&2
        exit 1
    fi
    """
}
