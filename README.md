# European temperature change points and atmospheric transport, 1901–2025

An exploratory, reproducible investigation of European temperature series, candidate dates 1988, 1999 and 2014, and how marine and atmospheric conditions might relate to them. The 162-station network is a sample, not a population-wide or area-weighted climate estimate. The dates are statistical hypotheses, not established physical climate regime changes or causal attribution. Gradual warming can produce apparent change points when represented by piecewise-constant models.

## Explore the investigation

[Open the interactive atlas](index.html). The same relative-path static site can be served by GitHub Pages from the repository root (`main`, `/ (root)`); no build, API, credentials, or external data requests are needed. The repository name is `northwest-europe-climate-breaks`. For local preview, run `python -m http.server 8000 --bind 127.0.0.1` from this directory and open `http://127.0.0.1:8000/`.

The static website consumes the compact, versioned [browser-data manifest](web-data/manifest.json): per-station time series, seasons, model evaluation and atmospheric origin comparisons. Full-precision derived scientific CSVs are in each stage's results directory. Browser JSON is display-rounded.

- [Methods and limitations](docs/methods.md)
- [Findings and corrections](docs/findings.md)
- [Reproduction guide](docs/reproduce.md)
- [Exact source manifest](data_sources.json)
- [Data and attribution policy](docs/data-policy.md)
- [Browser data contract](docs/web-data.md)
- [Frozen output hashes](docs/result_manifest.json) and [input/replay manifest](docs/replay_manifest.json)

## Eight preserved research stages

| Stage | Question |
|---|---|
| 01-knmi | De Bilt homogenized versus daily observations, annual steps versus continuous warming. |
| 02-eurobreaks | European station/season blind BIC comparisons and start/minimum sensitivity. |
| 03-physics | Regional SST, circulation, soil, radiation and limited ERA5 point associations. |
| 04-residuals | Ridge reconstruction, blocked/frozen/rolling holdout and residual break comparisons. |
| 05-structural | Bootstrap tests for slope stability and failed frozen autumn reconstruction. |
| 06-maritime | North Sea distance, held-out SST information and sampling sensitivity. |
| 07-transport | 72-hour near-surface kinematic paths and whether exposure improves reconstruction. |
| 08-origins | Backward 3D pressure trajectories, origin mix/thermal decomposition and resolution sensitivity. |

All eight original analysis stages are included as source, with narrow platform adaptations for compiler/export and invocation only. The versioned full-precision tables and source hashes preserve positive and negative findings.

## Quick verification (Python standard library only)

    python -I -S scripts/reproduce.py

No dependency installation or dataset download is needed for saved-result verification. A plain `python scripts/reproduce.py` also works; `-I -S` demonstrates the standard-library-only path. Git is configured by `.gitattributes` to preserve the published byte sequences, including original line endings; a normalized or edited scientific file correctly fails the hash check. Frozen-input mode (requires numerical dependencies and exact separately held compact replay inputs, which are not distributed here) reruns eight analyses; optional full regeneration is a separate task requiring dependencies, exact raw source records, numerical solvers and trajectory computation. See the [reproduction guide](docs/reproduce.md). No credentials, original bulk NetCDF files, downloaded source archives, individual raw endpoints or binaries are included.

## Publication boundary

This is a derived-only research release. The original project analysis, build and viewer code is licensed under the [MIT License](LICENSE), copyright 2026 sCyborg. This license does not apply to third-party data, source-specific notices, provider products or independently held rights; see the [source-specific data policy](docs/data-policy.md) and [visible attribution](sources.html). Original and reconstructible monthly GHCN-M station records remain withheld. A public URL is not a redistribution license.

The original raw inputs and compact frozen replay caches are not distributed. All 519 acquired inputs have recorded byte counts and SHA-256 observations (493 bulk NetCDF files, 54,581,702,684 bytes). A later independent recheck found conflicting digests for six bulk inputs, so their historical byte identity is disputed; 513 records have no reported conflicting digest. The first and differing later hashes remain recorded separately. See the [source-byte provenance correction](docs/raw-provenance-discrepancies.md). A new fetch can differ from the original snapshot, and exact full raw replay is not established. The [release notes](RELEASE.md) distinguish validated results and outstanding reproducibility limitations.
