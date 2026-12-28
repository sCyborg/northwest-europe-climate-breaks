# Research release — 28 December 2026

- Eight preserved analysis stages; 162-station sample in 30 countries, common period 1961–2025; extended De Bilt annual record 1901–2025.
- Static five-view atlas uses the exact derived table and station-series payloads. Hosted under a repository subpath or any static local server. It makes no provider requests.
- Original analysis, build and viewer code: MIT, copyright 2026 sCyborg. Source-specific data rights are separate; see [notices](sources.html) and [data policy](docs/data-policy.md). Original station archives, reconstructible monthly GHCN-M data, raw global fields, individual trajectory endpoints, binaries, private QA and caches are excluded.
- Saved result and browser-payload integrity can be checked with `python scripts/reproduce.py`. Independent frozen-input replay previously matched all 34 selected output hashes, using exact local compact replay inputs that are not distributed here. All 519 original source files are SHA-256 pinned, including the 493 bulk NetCDF inputs (54,581,702,684 bytes). This does not establish a fresh raw-provider replay or guarantee upstream availability: later downloads must match the pinned byte fingerprints or be treated as new source revisions.
- The 1988, 1999 and 2014 dates are exploratory statistical candidates, not established physical climate transitions or causal attribution. Retrospective and held-out reconstructions use contemporaneous observations, not forecasts.

All scientific tables and packed origin payloads are unchanged from the reviewed integrated candidate; release changes are code-license and publication-facing wording, not new scientific results.
