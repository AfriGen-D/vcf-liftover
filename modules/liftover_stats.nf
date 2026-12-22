/*
========================================================================================
    Liftover Statistics Process
========================================================================================
    Generates comprehensive statistics and reports for the liftover process
========================================================================================
*/

process LIFTOVER_STATS {
    tag "liftover_statistics"
    label 'python'

    publishDir "${params.outdir}/reports", mode: 'copy'

    input:
    path liftover_logs
    path final_vcfs
    val chain_file      // resolved path; params.chain_file is null when auto-derived
    val target_fasta

    output:
    path "liftover_summary_report.html", emit: report
    path "liftover_statistics.txt", emit: stats
    path "sample_summary.csv", emit: csv

    script:
    """
    generate_liftover_stats.py \\
        --source-build ${params.source_build} \\
        --target-build ${params.target_build} \\
        --chain-file "${chain_file}" \\
        --target-fasta "${target_fasta}" \\
        --chr-mapping "${params.chr_mapping ?: 'None'}" \\
        --outdir ${params.outdir}
    """
}
