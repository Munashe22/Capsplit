# Final report

| File | What it is |
|---|---|
| `final_report.qmd`, `final_report.pdf` | The paper, 7 pages (Quarto, Typst PDF) |
| `references.bib` | BibTeX entries |
| `make_figures.py`, `figures/` | The paper's four figures. One is a schematic; the others are drawn from `results/published/` (`rq2/tables/`, `rq4/tables/`, `experiment_main/tables/`) |
| `check_numbers.py` | Recomputes many of the numbers behind it from committed result files |

The paper cites supplemental material as S1 to S10. It is submitted with the paper and is not kept
here. The source table below covers its numbers too.

## Build

Quarto 1.4 or later (written with 1.7.32). No LaTeX needed.

```bash
PYTHONPATH=src python report/make_figures.py   # needs matplotlib and numpy
quarto render report/final_report.qmd
python report/check_numbers.py
```

## Where the numbers come from

"Script" means `check_numbers.py` checks at least the headline values in that row.
The rest were copied by hand from the named file.

| Topic | Source | Script |
|---|---|---|
| Method: definitions, proofs | `docs/proofs.md`, `docs/design/blueprint.md` §2 | no |
| Method: grid worlds | `docs/design/blueprint.md` §2.1, `docs/design/rq2.md`, `docs/results/rq3-phase1.md` §1, `docs/design/rq4.md` §5.2 | no |
| Method: estimator coverage 200/200 | `docs/results/pilot.md` §5 | no |
| RQ1 | `results/published/rq1/`, `docs/results/rq1.md`, `docs/preregistration/rq1.md` | yes |
| RQ2 early gain (pilot) | `docs/results/pilot.md` §4 | no |
| RQ2 time to cross | `results/published/rq2/tables/`, `docs/results/rq2.md` (the fitted slope −0.844 is from the doc) | yes |
| RQ3 tabular | `results/published/rq3_phase1/report/tables/`, `results/published/rq3_phase1/`, `docs/results/rq3-phase1.md` | yes |
| RQ3 sequence task | `results/published/experiment_main/`, `docs/results/rq3-phase2.md`, `docs/verification/rq3-phase2-rederivation.md` (16,000 samples per prompt follows from the design) | yes |
| RQ4 | `results/published/rq4/`, `docs/results/rq4.md` (SRR/NDR settings: DECISIONS RQ4-5, RQ4-6) | yes |
| Language model | `results/published/lm_main/report/`, `docs/results/language-model.md`, `docs/preregistration/language-model.md` | yes (L1 per-seed ranges: no) |
| Language model: discovery | `docs/results/language-model.md` (discovery section), `docs/DECISIONS.md` L22 (timing) | yes |
| Language model: KL layer | `results/published/lm_main/kl/tables/` (`k1.csv`, `k2_groups.csv`, `per_problem.csv`) | yes |
| Language model: tail brackets | `results/published/lm_main/tail/` (`tail.json`, `tables/`) | yes |
| Reproducibility | git tags, run manifests, `README.md` (Figures), `scripts/make_figures.sh`, `docs/results/language-model.md` (Setup), `docs/results/rq3-phase2.md` §8, `docs/DECISIONS.md` RQ4-2 | no |
| Limitations | `docs/DECISIONS.md` (F-2, H47, RQ3P1-1, RQ3P1-2) | no |

## Citations

Checked on 2026-12-03 against the arXiv abstract pages (Williams 1992 against Crossref).
Most were checked at abstract level only. The leave-one-out estimator was confirmed in
Section 2.3 of Ahmadian et al. The support-retention and net-discovery definitions rest on
`docs/verification/invisible-leash-scores.md` (arXiv v4), which Munashe Mhlanga signed off on
2026-12-15.

## Departure from pre-registration

RQ4's pre-registration asked for a person to check `docs/verification/invisible-leash-scores.md` against
the paper before the scores were reported. The check was done on 2026-12-15, after they were. This is
logged in `docs/DECISIONS.md` RQ4-6.
