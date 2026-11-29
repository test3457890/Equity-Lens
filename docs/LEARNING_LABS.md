# Learning laboratory migration

| 2020 notebook | Date | Independent Studio module | Status |
|---|---|---|---|
| Untitled Python notebook | July 6 | Python foundations and data inspection | inspect original privately; planned |
| Linear Regression | July 7 | synthetic regression, residuals and holdout metrics | reconstructed in local v0.2 |
| Logistic Regression | July 8 | synthetic binary classification, probability calibration | dedicated learning module planned; fairness benchmark exists |
| Yelp Review Sentiment Classification | July 9 | authored toy text classification, confusion matrix, vocabulary | reconstructed in local v0.2; not actual Yelp data |
| Neural Networks: Conscientious Cars | July 10 | synthetic image pattern recognition | reconstructed in local v0.2; not driving AI |
| Conscientious Cars Part 2 | July 13 | synthetic perturbation and robustness tests | planned |
| COMPAS 1, 2, 3 | July 13–16 | aggregate historical audit, fairness metrics and synthetic models | reconstructed in local v0.2 |

Every module should share a common experiment interface, dataset manifest, train/validation/test split, metrics registry, run log, aggregate export and test suite. Record real dataset rights and sources separately. Do not execute imported notebooks automatically. Notebook ingestion must use safe parsing and explicit review; export new original exercises rather than redistribute course worksheets.
