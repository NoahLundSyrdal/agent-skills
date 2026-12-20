# Experiment results

Complete paired blocks: **6/6**.
Excluded unpaired trial rows: **0**.
Total accounted USD (including excluded rows and reconciliations): **$0.000144**.
Of that, reconciled interrupted attempts: **$0.000000**.

## Accuracy

| Arm | Accepted / trials | Acceptance | Allowance exhausted |
| --- | ---: | ---: | ---: |
| direct | 3/6 | 50.0% | 0 |
| verify | 6/6 | 100.0% | 0 |

### Paired accuracy differences

Paired percentile bootstrap (95%, 2,000 resamples of whole blocks, fixed seed). Use this interval only when blocks are independent; use a cluster bootstrap for correlated repeats.

| Arm − baseline | Difference (pp) | 95% CI (pp) |
| --- | ---: | ---: |
| verify − direct | +50.0 | [+16.7, +83.3] |

## Cost

| Arm | Input tokens | Output tokens | Total estimated USD | Mean estimated USD / trial |
| --- | ---: | ---: | ---: | ---: |
| direct | 24 | 6 | 0.000048 | 0.000008 |
| verify | 48 | 12 | 0.000096 | 0.000016 |

## Wall-clock time

| Arm | Median seconds / trial | Total trial seconds |
| --- | ---: | ---: |
| direct | 0.0000 | 0.0001 |
| verify | 0.0000 | 0.0001 |

