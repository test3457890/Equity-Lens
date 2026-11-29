# Data provenance and source boundaries

## Simulated benchmark
Generated locally by audit.py, deterministic seed 42 by default. Artificial group categories, non-person records, simulated measurement bias. No external dataset needed. Record seed and split counts in aggregate export.

## Original 2020 coursework
Private notebooks and group documents informed the topics. The new source is independently written. Historical claims in RESEARCH_HISTORY.md and RESEARCH_UPDATE.md are not verified reproductions. No classroom source, student identities or private links in this repository.

## Retrospective COMPAS audit
Public reference: https://github.com/propublica/compas-analysis/blob/master/compas-scores-two-years.csv
Methodology: https://www.propublica.org/article/how-we-analyzed-the-compas-recidivism-algorithm

Review source terms, rights and institutional rules before downloading. Do not commit the CSV: it contains person-level records. Use the desktop Open CSV audit action with an authorized local copy. For a CLI aggregate report, use an explicit output path outside the repository. The historical score audit reads a limited schema, uses a fixed existing score threshold, rejects unexpected demographic category strings, and excludes raw names and individual rows. Small group denominators are suppressed, but this is not a formal anonymity guarantee. Recorded recidivism is not a complete measure of behavior. The pinned source dataset was audited in an ephemeral CI runner and the Python result matched the independent aggregate calculation. No raw records were committed or uploaded as artifacts. See [historical validation](HISTORICAL_VALIDATION.md).

## Education and road-symbol labs
Locally authored toy sentences and procedurally generated patterns. Not actual Yelp reviews, camera data, or driving footage. The road-symbol lab classifies artificial circles, triangles and squares. External image datasets, labels and model weights require explicit license, source and privacy review before integration.
