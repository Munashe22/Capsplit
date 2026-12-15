# Final report

| File | What it is |
|---|---|
| `final_report.qmd`, `final_report.pdf` | The paper, 6 pages (Quarto, Typst PDF) |
| `supplement.qmd`, `supplement.pdf` | Supplemental material, 5 pages; the paper cites it as S1 to S10 |
| `references.bib` | BibTeX entries for both |
| `make_figures.py`, `figures/` | The paper's two figures, drawn from `docs/rq2/tables/` and `docs/rq4/tables/` |
| `check_numbers.py` | Recomputes many of the numbers in both documents from committed result files |

## Build

Quarto 1.4 or later (written with 1.7.32). No LaTeX needed.

```bash
PYTHONPATH=src python report/make_figures.py   # needs matplotlib and numpy
quarto render report/final_report.qmd
quarto render report/supplement.qmd
python report/check_numbers.py
```

## Where the numbers come from

"Script" means `check_numbers.py` checks at least the headline values in that row.
The rest were copied by hand from the named file.

| Topic (paper and supplement) | Source | Script |
|---|---|---|
| Method: definitions, proofs | `docs/proofs.md`, `docs/blueprint.md` §2 | no |
| Method: grid worlds | `docs/blueprint.md` §2.1, `docs/rq2-time-to-cross-design.md`, `docs/rq3-phase1.md` §1, `docs/rq4-passk-design.md` §5.2 | no |
| Method: estimator coverage 200/200 | `docs/pilot-report.md` §5 | no |
| RQ1 | `results/published/rq1/`, `docs/rq1-planted.md`, `docs/rq1-preregistration.md` | yes |
| RQ2 early gain (pilot) | `docs/pilot-report.md` §4 | no |
| RQ2 time to cross | `docs/rq2/tables/`, `docs/rq2-time-to-cross.md` (the fitted slope −0.844 is from the doc) | yes |
| RQ3 tabular | `docs/rq3/tables/`, `results/published/rq3_phase1/`, `docs/rq3-phase1.md` | yes |
| RQ3 sequence task | `results/published/experiment_main/`, `docs/report.md`, `docs/gate2.md` (16,000 samples per prompt follows from the design) | yes |
| RQ4 | `docs/rq4/`, `docs/rq4-passk.md` (SRR/NDR settings: DECISIONS RQ4-5, RQ4-6) | yes |
| Language model | `results/published/lm_main/report/`, `docs/report_lm.md`, `docs/preregistration_lm.md` | yes (L1 per-seed ranges: no) |
| Language model: discovery | `docs/report_lm.md` (discovery section), `docs/DECISIONS.md` L22 (timing) | yes |
| Language model: KL layer | `results/published/lm_main/kl/tables/` (`k1.csv`, `k2_groups.csv`, `per_problem.csv`) | yes |
| Language model: tail brackets | `results/published/lm_main/tail/` (`tail.json`, `tables/`) | yes |
| Reproducibility | git tags, run manifests, `README.md` (Figures), `scripts/make_figures.sh`, `docs/report_lm.md` (Setup), `docs/report.md` §8, `docs/DECISIONS.md` RQ4-2 | no |
| Limitations | `docs/DECISIONS.md` (F-2, H47, RQ3P1-1, RQ3P1-2) | no |

## Citations

Checked on 2026-12-03 against the arXiv abstract pages (Williams 1992 against Crossref).
Most were checked at abstract level only. The leave-one-out estimator was confirmed in
Section 2.3 of Ahmadian et al. The support-retention and net-discovery definitions rest on
`docs/notes/invisible-leash-scores.md` (arXiv v4), which still awaits a person's sign-off.

## Known open point

No person has yet checked `docs/notes/invisible-leash-scores.md` against the paper, as RQ4's
pre-registration asked. This is logged as a departure in `docs/DECISIONS.md` RQ4-6.
