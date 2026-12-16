# capsplit

**When reinforcement learning improves a policy, did it learn something new, or does it just do more
often what it could already do?**

DSAN 6650 final project by Bilal Malik, Sazan Khalid, Munashe Mhlanga and Mohammad Yassin.
Read the paper: **[report/final_report.pdf](report/final_report.pdf)**

## What this project does

A trained policy can beat its starting policy in two ways. It can produce more often what it already
produced sometimes (**reliability**), or reach what it effectively could not reach before
(**capability**). Success rate and pass@k can rise in both cases, so they cannot tell the two apart.

`capsplit` splits the gain in success probability into those two parts at a stated sampling budget, and
compares the trained policy with re-tempered copies of the base policy. We test it in grid worlds and a
small sequence task where every probability can be computed exactly, then try a sampled version on a
0.5B language model.

| Question | What we found |
|---|---|
| **RQ1.** Do the labels recover planted answers? | Yes, all 624 cases. This confirms cases we had already seen; it is not a blind test. |
| **RQ2.** How long until a rare solution becomes reachable? | Close to inversely with its base probability on an isolated route. |
| **RQ3.** Which training signals create capability? | In the sequence task every signal did on trained prompts, and almost none of it transferred to held-out prompts. In the tabular grid world teacher data made a rare route lastingly reachable and plain RL did not. |
| **RQ4.** How often is a pass@k rule wrong? | It agreed with our label on 98.6% of one set of runs and 55.0% of another. |
| **Language model** | The null check failed and the held-out test was inconclusive, so this part is suggestive only. |

## Setup

Requires Python 3.10 or later.

```bash
git clone https://github.com/pinktownscavenger/capsplit.git
cd capsplit
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev,deep,viz]"
pytest                             # about 4 minutes
```

| Extra | Adds | Needed for |
|---|---|---|
| `dev` | pytest | tests |
| `deep` | PyTorch | the sequence task and the experiment harness |
| `viz` | matplotlib | figures |
| `lm` | pinned PyTorch, transformers, peft | the language-model experiment (Python 3.11 or later) |

## Usage

Split a gain by hand. Each policy is a map from solution to probability:

```python
from capsplit import split

base    = {"short": 0.30, "long": 0.001}
trained = {"short": 0.50, "long": 0.200}
split(base, trained, correct={"short", "long"}, n=64)
# reliability gain 0.2 ("short" was reachable), capability gain 0.199 ("long" was not)
```

Run an experiment from a config with the harness. `configs/dummy.json` finishes in seconds:

```bash
python -m capsplit.harness run configs/dummy.json --out results
python -m capsplit.harness report results/dummy
```

[docs/harness.md](docs/harness.md) explains configs and how to add a task, policy or trainer.

## Reproduce the results

**Figures and numbers**, from committed files, in about a minute:

```bash
scripts/make_figures.sh            # redraws all 43 study figures and compares them with the committed ones
python report/check_numbers.py     # recomputes the paper's numbers
```

**Full experiments.** Raw runs are written under `results/`, which git ignores. The sequence task, for example,
takes about 6.5 hours with 6 workers:

```bash
python -m capsplit.harness run configs/main.json --out results --workers 6
python -m capsplit.harness report results/main
python -m capsplit.harness verdicts results/main
```

Each study's write-up lists its own commands:

| Study | Pre-registration | Write-up | Published outputs |
|---|---|---|---|
| RQ1, planted cases | [rq1](docs/preregistration/rq1.md) | [rq1](docs/results/rq1.md) | [results/published/rq1](results/published/rq1) |
| RQ2, time to cross | [rq2](docs/preregistration/rq2.md) | [rq2](docs/results/rq2.md) | [results/published/rq2](results/published/rq2) |
| RQ3, tabular grid world | [rq3-phase1](docs/preregistration/rq3-phase1.md) | [rq3-phase1](docs/results/rq3-phase1.md) | [results/published/rq3_phase1](results/published/rq3_phase1) |
| RQ3, sequence task | [rq3-phase2](docs/preregistration/rq3-phase2.md) | [rq3-phase2](docs/results/rq3-phase2.md) | [results/published/experiment_main](results/published/experiment_main) |
| RQ4, pass@k rule | [rq4](docs/preregistration/rq4.md) | [rq4](docs/results/rq4.md) | [results/published/rq4](results/published/rq4) |
| Language model | [language-model](docs/preregistration/language-model.md) | [language-model](docs/results/language-model.md) | [results/published/lm_main](results/published/lm_main) |

A rerun may not match the committed numbers exactly, because PyTorch results vary between machines.

## Repository layout

| Path | Contents |
|---|---|
| `report/` | The paper, its source, figures and number checks ([guide](report/README.md)) |
| `src/capsplit/` | The library: exact split, tempering, grid worlds, sequence task, tabular training, estimators |
| `src/capsplit/harness/` | Config-driven experiment runner; `lm/` holds the language-model experiment |
| `experiments/` | One script per study, plus the pilot |
| `configs/` | Experiment configs read by the harness |
| `scripts/` | Figure rebuild, publishing, and independent re-derivations of headline results |
| `results/published/` | Tables, figures and verdicts behind the paper |
| `docs/` | Proofs, designs, pre-registrations, write-ups and checks ([index](docs/README.md)) |
| `tests/` | Unit and regression tests; CI runs them on every pull request |

## Contributing

Open an issue, branch from `main` (`feat/`, `fix/`, `exp/` or `docs/`), and open a pull request that
references the issue. CI must pass and a teammate reviews before it is merged. Use
[Conventional Commits](https://www.conventionalcommits.org), for example `fix(rq1): ...`. Keep raw runs,
data and model weights out of git; copy only what a write-up cites into `results/published/`.
