# capsplit

**Separating learned capability from pre-existing reliability in reinforcement learning.**
DSAN 6650 final project.

## Abstract

When a trained policy beats its starting policy, the gain can have two sources:
the policy may produce more reliably what it already produced occasionally, or it
may reach what it effectively could not reach before. Mean return, success rate and
pass@k rise under both, yet the two have opposite implications, because reliability
gain may be reproducible by sampling the original policy more carefully, while
capability gain means training added something new.

This project defines a measurable split of the change in success probability,
J(π₁) − J(π₀), into a reliability term (`Δ_rel`) on correct solutions the starting
policy could reach within a stated sampling budget N, and a capability term
(`Δ_cap`) on those it could not. The two terms sum exactly to the total change. We
pair the split with a budget-matched excess score, `E_N`, which compares the trained
policy with the best re-tempered version of the starting policy across per-step and
sequence-level tempering. Together they place each improvement in one of four cells:
pure sharpening, compounded sharpening, reweighting among reachable solutions, or
capability that no sampling baseline can reproduce.

We validate the measure in small grid worlds where trajectories can be enumerated
exactly and the true answer can be planted, then apply it to a verifiable-reward
sequence task with a controlled amount of structure shared between common and rare
solutions. We also measure how often a pass@k decision rule misdiagnoses a run. The
project does not claim to settle whether RL expands capability in large language
models; it supplies a measurement with proven properties, validated where the answer
is known.

## Status

As of 2026-12-15. The final report is not written yet.

**Done**

- **Proofs.** [docs/proofs.md](docs/proofs.md) is frozen at tag `proofs-frozen`. A teammate
  re-derived sections 1 to 6; section 7 (time to cross) was checked and signed off by Bilal.
- **RQ2, time to cross.** Pre-registered and run; results in
  [docs/rq2-time-to-cross.md](docs/rq2-time-to-cross.md).
- **RQ3, Phase 2 (sequence task).** Pre-registered and run with the experiment harness
  (`src/capsplit/harness/`), 240 runs at 10 seeds; results in [docs/report.md](docs/report.md).
- **RQ3, Phase 1 (tabular grid world).** Pre-registered (tag `rq3p1-prereg-frozen`) and run:
  5×5 grid, 3 layouts, 5 arms, 20 seeds. P1–P4 all supported: plain RL and an entropy bonus
  gave no lasting capability gain, while teacher data did. Plain RL rarely sampled the rare
  route, which makes P1 a weak test. Results in [docs/rq3-phase1.md](docs/rq3-phase1.md).
- **One-command figures.** `scripts/make_figures.sh` rebuilds all 43 committed figures from
  committed files and checks them against the committed PNGs (Munashe,
  [#10](https://github.com/pinktownscavenger/capsplit/issues/10)); see "Figures" below.
- **RQ4, pass@k misdiagnosis.** Pre-registered and run in both phases, with SRR/NDR scores;
  results in [docs/rq4-passk.md](docs/rq4-passk.md).
- **Label rule decided.** H12/H39 is the primary 2×2 label and D2 is reported alongside it
  (`docs/DECISIONS.md`, F-1). RQ3 Phase 2 stays at 10 seeds, a disclosed deviation from the
  blueprint's 20 (F-2).
- **Local language-model experiment.** Pre-registered (tag `lm-prereg-frozen`) and run on
  Qwen2.5-0.5B, with function-space (KL) and tail layers; results in
  [docs/report_lm.md](docs/report_lm.md). Its null check failed, as the report's warnings state.
- **Code pre-review.** [docs/notes/code-review-metrics.md](docs/notes/code-review-metrics.md)
  found no bug that changes a reported number.

**Still to do**

- **RQ1 final sweep** (Muhammad, [#9](https://github.com/pinktownscavenger/capsplit/issues/9)).
  Only the pilot run exists ([docs/pilot-report.md](docs/pilot-report.md)).
  `experiments/pilot_rq1.py` must record the H12 label as well as D2 first (review finding M1).
- **RQ2 training dynamics across algorithms** (exact PG, REINFORCE, Q-learning) and the
  4×4 and 6×6 worlds. Not run; RQ3 Phase 1 covers one algorithm (RLOO) on one size.
- **The final report**, covering RQ1 to RQ4.

The pilot report is kept as the record of the pilot and is not updated.

## Setup

Requires Python 3.10 or later. The `deep` extra adds `torch`, which the sequence task
and the harness need; `viz` adds `matplotlib` for figures.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev,deep,viz]"
pytest                         # about 3 minutes
scripts/make_figures.sh        # about 1 minute: rebuilds every report figure and checks it (see "Figures")
```

To rerun an experiment from scratch, use the commands in its results doc. For RQ3 Phase 2
([docs/report.md](docs/report.md) §8; about 6.5 hours with 6 workers):

```bash
python -m capsplit.harness run configs/main.json --out results --workers 6
python -m capsplit.harness report results/main
python -m capsplit.harness verdicts results/main
```

The other studies' rerun commands are listed under [Where to find each result](#where-to-find-each-result).
`python experiments/run_pilot.py --quick` reruns the pilot only. It is kept as the record of
[docs/pilot-report.md](docs/pilot-report.md) and is superseded by the commands above.

Raw runs go under `results/`, which is git-ignored. Outputs the docs cite are
copied to the tracked `results/published/`.

## Figures

Every committed report figure can be rebuilt from committed files, with no raw runs:

```bash
pip install -e ".[deep,viz]"
scripts/make_figures.sh              # about 1 minute; draws under results/figures/ and compares
scripts/make_figures.sh --in-place   # overwrite the committed figures instead
scripts/make_figures.sh --list       # the 11 figure sets and the folder each one reads
```

Each figure is drawn by the same function the report step uses, from the tables or JSON that
step publishes (`docs/rq2/tables`, `docs/rq4`, `results/published/`). The RQ3 Phase 1 figures
are drawn from the saved policies and training logs in `results/published/rq3_phase1/`. The script compares
every rebuilt PNG with the committed one on pixels, not bytes: a figure matches when it has the
same size and at most 0.1% of its pixels differ by more than 8 levels (`--share`, `--level`).
It exits non-zero if any figure is missing or differs. The committed figures were drawn with
matplotlib 3.11.2, so other versions may need a looser tolerance.

Two tables can only be written from raw runs:

- `docs/rq2/tables/arm_b_traces.csv`, the median rare-route trace behind `arm_b_traces.png`,
  is published. It was written by `python experiments/rq2_time_to_cross.py report` after
  fresh `arm-a`, `robust` and `arm-b` runs (about 28 minutes with the three arms in parallel).
  Those runs reproduced every integer and crossing fraction in the committed RQ2 tables, with
  floats within 2e-14 relative.
- `docs/rq4/tables/unit_j.csv`, the per-prompt J0 and J1 behind `disagreement_examples.png`,
  is published. It was written by `python experiments/rq4_passk.py score` on the original
  Phase 2 `results/main`, because a rerun doesn't reproduce the committed labels (DECISIONS
  RQ4-2, RQ4-5). That run reproduced every other committed RQ4 table and `verdicts.json`
  byte for byte.

The run commands are in [docs/rq2-time-to-cross.md](docs/rq2-time-to-cross.md) and
[docs/rq4-passk.md](docs/rq4-passk.md).

## Where to find each result

| Study | Pre-registration | Results | Tables, figures, verdicts | Rerun |
|---|---|---|---|---|
| RQ1, planted cases | None (plan in [blueprint.md](docs/blueprint.md)) | Pilot only: [pilot-report.md](docs/pilot-report.md) | `results/` (not published yet) | `python experiments/pilot_rq1.py` |
| RQ2, time to cross | [rq2-preregistration.md](docs/rq2-preregistration.md) | [rq2-time-to-cross.md](docs/rq2-time-to-cross.md) | `docs/rq2/` | Results doc §7 |
| RQ3 Phase 1, tabular grid world | [rq3-phase1-preregistration.md](docs/rq3-phase1-preregistration.md) | [rq3-phase1.md](docs/rq3-phase1.md) | `docs/rq3/`; saved policies in `results/published/rq3_phase1/` | Results doc §8 |
| RQ3 Phase 2, sequence task | [preregistration.md](docs/preregistration.md) | [report.md](docs/report.md) | `results/published/experiment_main/` | Results doc §8 |
| RQ3 Phase 2 addenda: budget curve, discovery | [prediction_discovery.md](docs/prediction_discovery.md) | [harness.md](docs/harness.md) §8–9 | `results/published/budget_curve_main/`, `results/published/seedstudy/` (the pre-registration's `docs/seedstudy/` paths moved here) | [harness.md](docs/harness.md) §8–9 |
| RQ4, pass@k misdiagnosis | [rq4-preregistration.md](docs/rq4-preregistration.md) | [rq4-passk.md](docs/rq4-passk.md) | `docs/rq4/` | Results doc §6 |
| Language model | [preregistration_lm.md](docs/preregistration_lm.md) | [report_lm.md](docs/report_lm.md) | `results/published/lm_main/` | [RUNBOOK.md](docs/RUNBOOK.md) |

Studies that finished before the move to `results/published/` keep their outputs in `docs/`; later ones
publish under `results/published/`. Figures are rebuilt in place by `scripts/make_figures.sh`.

**Background:** [project-plan.pdf](docs/project-plan.pdf) (definitions and hypotheses),
[blueprint.md](docs/blueprint.md) (technical design), [proofs.md](docs/proofs.md) (re-derived in
[notes/proofs-rederivation.md](docs/notes/proofs-rederivation.md)), [explainer.md](docs/explainer.md)
(plain-language introduction), [DECISIONS.md](docs/DECISIONS.md) (every design decision with its reason),
[harness.md](docs/harness.md) (developer guide).

**Working documents** (kept as the record; superseded by the docs above): `*-design.md` and
`*-plan.md` per study, [pilot-blueprint.md](docs/pilot-blueprint.md), [TASKS.md](docs/TASKS.md),
[gate2.md](docs/gate2.md), [lm_design.md](docs/lm_design.md),
[base_verification.md](docs/base_verification.md), [slides.md](docs/slides.md) and `docs/notes/`.

## Code layout

| Path | Contents |
|---|---|
| `src/capsplit/core.py` | Original dict-based split and pass@N (reference for tests) |
| `src/capsplit/engine.py` | Compiled trajectory tables and exact probabilities |
| `src/capsplit/tempering.py` | Sequence tempering and the refined frontier |
| `src/capsplit/evaluate.py` | `evaluate`, `evaluate_benchmark` and the D2 label |
| `src/capsplit/worlds.py` | Grid worlds with exact trajectory enumeration |
| `src/capsplit/planted.py` | Frozen RQ1 planted-case generators |
| `src/capsplit/train/` | Tabular policy gradient and sequence RLOO |
| `src/capsplit/seqtask/` | Sequence task, policy network and pre-training |
| `src/capsplit/estimator.py` | Sampled split and sample-size bounds |
| `src/capsplit/diagnostics.py` | The pass@k rule and its scoring |
| `src/capsplit/runlog.py` | Run directories and manifests |
| `src/capsplit/crossing.py` | Time to cross, log-log slopes, and the isolated-route scalar model (RQ2) |
| `src/capsplit/harness/` | Plug-in experiment harness: tasks, policies, trainers, backends, runner, report |
| `src/capsplit/harness/lm/` | The language-model experiment, with its own CLI (`python -m capsplit.harness.lm`) |
| `configs/` | Harness experiment configs (`main.json` is the RQ3 Phase 2 run, `rq4_grid.json` the RQ4 Phase 1 sweep) |
| `experiments/pilot_rq1.py` | RQ1 driver: H12 and D2 labels for the frozen planted cases |
| `experiments/rq2_time_to_cross.py` | RQ2 runs (`arm-a`, `robust`, `arm-b`, `sampled`) and `report` |
| `experiments/rq3_phase1.py` | RQ3 Phase 1 config generator, analysis and verdicts |
| `experiments/rq4_passk.py` | RQ4: score the pass@k rule against the 2×2 label |
| `experiments/reference_world.py` | The shared 4×4 world and its bases, used by RQ2, the pilot and the tests |
| `experiments/pilot_*.py`, `run_pilot.py` | The pilot, kept as the record of [pilot-report.md](docs/pilot-report.md) |
| `scripts/make_figures.sh` | Rebuild every report figure from published files and check it against the committed PNG |
| `scripts/` (other) | Language-model publishing and independent re-derivation checks |
| `tests/` | Unit and regression tests (`tests/lm/` needs the `lm` extra) |

## Workflow

Branch per issue (`feat/...`, `exp/...`), open a PR, one teammate reviews, then merge
to `main`. Commit small and often; the commit history is graded.
