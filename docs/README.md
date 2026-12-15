# Documentation

Start with the [paper](../report/final_report.pdf). These documents hold the detail behind it.

| Document | What it is |
|---|---|
| [proofs.md](proofs.md) | Proofs of every stated result (tag `proofs-frozen`) |
| [DECISIONS.md](DECISIONS.md) | Every design decision and deviation, with its reason |
| [harness.md](harness.md) | Developer guide to the experiment harness |
| [language-model-runbook.md](language-model-runbook.md) | How to run the language-model experiment |
| [design/](design) | Project plan, technical blueprint, and one design per study |
| [preregistration/](preregistration) | Hypotheses and pass or fail criteria, frozen before each final run |
| [results/](results) | One write-up per study, plus the pilot |
| [verification/](verification) | Independent re-derivations, the metric code review, and the check of the Wu et al. score definitions |

"RQ3 Phase 1" is the tabular grid world and "RQ3 Phase 2" is the sequence task.

**Pre-registrations.** Only file paths in these documents were updated when the folder was reorganised on
2026-12-15. The frozen originals are at the tags `rq1-frozen`, `rq2-frozen`, `rq3p1-prereg-frozen`,
`gate1-frozen`, `rq4-frozen` and `lm-prereg-frozen`. Recorded JSON outputs keep the paths they were
written with. The older paths `docs/experiment_main/` and `docs/seedstudy/` are now under `results/published/`.

## Figures

`scripts/make_figures.sh` redraws every study figure with the same function its report step uses, and compares
it with the committed PNG. A figure matches when it has the same size and at most 0.1% of its pixels differ by
more than 8 levels (`--share`, `--level`). The committed figures were drawn with matplotlib 3.11.2, so other
versions may need a looser tolerance. `--in-place` overwrites the committed figures and `--list` shows the sets.

Two published tables can only be written from raw runs:

- `results/published/rq2/tables/arm_b_traces.csv`, from `python experiments/rq2_time_to_cross.py report` after
  fresh `arm-a`, `robust` and `arm-b` runs (about 28 minutes in parallel).
- `results/published/rq4/tables/unit_j.csv`, from `python experiments/rq4_passk.py score` on the original RQ3
  Phase 2 runs. A rerun does not reproduce the committed labels (DECISIONS RQ4-2, RQ4-5).
