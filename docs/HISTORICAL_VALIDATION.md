# Historical COMPAS score audit

Independent aggregate calculation from the published ProPublica CSV, Git blob d5c382e68132f84f5bf901c1c53ab875d447bebd. No person-level records included. Source: https://github.com/propublica/compas-analysis/blob/master/compas-scores-two-years.csv ; methodology background: https://www.propublica.org/article/how-we-analyzed-the-compas-recidivism-algorithm/

The reference calculation parsed the source independently of Python, filtered using the application's screening window (within 30 days), recidivism flag and charge/score validity criteria, required the relevant nonmissing group fields and valid binary outcome and decile score, and compared existing deciles >=5 with recorded two-year outcome. No model training or individual prediction.

| Measure | Result |
|---|---:|
| Raw rows | 7,214 |
| Filtered rows | 6,172 |
| True positive | 1,733 |
| True negative | 2,345 |
| False positive | 1,018 |
| False negative | 1,076 |
| Accuracy | 66.07% |
| FPR | 30.27% |
| FNR | 38.31% |

| Race category (source terminology) | N | FPR | FNR |
|---|---:|---:|---:|
| African-American | 3,175 | 42.34% | 28.48% |
| Caucasian | 2,103 | 22.01% | 49.64% |

Two race categories suppressed by the minimum outcome denominator rule. This is a retrospective audit of an existing score using the application's selected filtering, not an exact reproduction of the ProPublica published analysis or the group's 2020 models. Recorded outcomes are not a complete measure of behavior. No operational use.

## Reproduce using an authorized local copy

```sh
python validate_compas.py /path/outside/repository/compas-scores-two-years.csv
```

The script checks the original Git blob identity, then uses the Python audit engine and checks expected aggregate counts. Both the independent source calculation and the Python exact-source replay succeeded. [GitHub CI evidence](https://github.com/test3457890/Equity-Lens/actions/runs/46279626519/job/141398616265) confirms the expected Git blob identity, 7,214 raw and 6,172 filtered rows, all four confusion-matrix counts and a true match result. Source SHA-256: `c451db85908b2f7fef1d83203bedf6b71ecda0d5af468d82ae62178f91d0cc7d`. The runner deletes its temporary copy after the job and does not upload it. Fixture tests are separate evidence. Do not commit the dataset or exports containing restricted information.
