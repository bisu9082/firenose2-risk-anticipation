Supplementary Data — Material-class-informed toxic-gas risk anticipation for
fires in commercial and industrial facilities (Kim, Lee, Yoo, Shin, Kang)
Journal of Hazardous Materials submission package, 2026-08-15

All raw fire records are public (NIST Fire Calorimetry Database, NIST TN 2077,
doi:10.6028/NIST.TN.2077). This package allows every table, figure and numeric
claim in the manuscript and Supporting Information to be regenerated.

Contents
  file_manifest.csv        210 candidate records by class folder; the parser
                           auto-rejects 30 corrupted (XML-error) files, leaving
                           160 closed-set + 20 wildland OOD fires (SI S1.1)
  fold_definitions.csv     Stratified 4-fold splits for seeds 0-4 (per-fire
                           train/test assignment; sklearn StratifiedKFold)
  arrays/                  Duration-normalized series (X.npy 160x4x301, y, dur,
                           Xood, durood), cached streaming features (fg_feats),
                           fixed-schedule streaming predictions (fg_fig_arrays:
                           Pd, Ps, t_call, haz, lead_plain, lead_hz)
  results/                 raw_results.csv (per-fold/seed CV outputs) and all
                           analysis summaries: experiment_summary.json (H1-H3),
                           fixed_grid_results.json / fg_seeds_results.json /
                           fixed_grid_curve.json (deployable-schedule analyses),
                           hazard_anticipation.json, si_extras.json (smoke
                           availability, threshold sweep, HCN scenarios),
                           smoke_ablation.json
  code/                    Analysis scripts (staged): analysis_main.py,
                           hazard_anticipation.py, fixed-grid re-evaluation and
                           diagnostics, ablations. Python 3.10, NumPy 2.2,
                           SciPy 1.15, scikit-learn 1.7
  figure_scripts/          One script per manuscript/SI figure
  literature/              DOI-verified toxic-yield source notes (species map)
  doi_verification_log.md  Citation-integrity log (CrossRef cross-check)
