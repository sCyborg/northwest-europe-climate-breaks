# Reproduce the research

## 1. Verification without data acquisition

No numerical packages, browser, compiler, source cache, credentials or network connection are required to verify saved results. Run this from an ordinary clean checkout with Python 3.12 (the script uses the standard library only). The isolated flags below also disable user-site packages and site initialization.

Git attributes preserve the exact sealed file bytes, including original line endings. Do not normalize CSVs or other sealed payloads: the published byte hashes intentionally detect such changes.

    python -I -S scripts/reproduce.py
    python scripts/fetch_data.py
    python scripts/prepare_full.py
    python scripts/run_full_stage.py origins

These default to offline verification/dry planning; no download or raw run. reproduce.py verifies all versioned scientific result and web payload hashes listed in the manifests.

## 2. Frozen-input replay

Numerical dependencies are needed only for computation/replay and full raw regeneration. Install `requirements.txt` in a clean environment for these optional workflows; historical browser stub tests and native raw solvers use additional tools. Python 3.12.4, NumPy 2.5.5, Matplotlib 3.11.2, netCDF4 1.7.6, cftime 1.6.7, shapely 2.2.0, pyshp 3.2.0, pyproj 3.8.0; Node 22.4.1 (historical DOM stub tests), clang 19.0.0git (Windows original). A platform with different libraries or rendering/fonts may produce small numerical/plot serialization differences, which must be reported and compared, not silently counted as exact reproducibility.

A compact frozen input snapshot can rerun every analysis without 54.6GB original gridded fields. docs/replay_manifest.json defines the exact relative input layout, byte sizes, hashes, stage commands and 34 expected table/HTML/figure output hashes. Existing source owners can provide the snapshot in a local directory with the specified layout; release of compact derived caches requires rights review. This repository does not include the exact frozen replay inputs, original source archives or optional large derived monthly caches. The default saved-results check above is fully usable without any of them.

    python scripts/reproduce.py --source-root <directory-with-exact-frozen-inputs> --stage all
    python scripts/reproduce.py --source-root <directory-with-exact-frozen-inputs> --stage 04-residuals

The helper copies only explicit compact frozen inputs to a unique ignored .cache/replay directory, verifies each SHA, forbids child Python network connections, constrains BLAS threads, and runs analysis in a fresh directory. It compares exact output hashes against the original snapshot. It never writes original inputs. On the original Windows dependency environment fresh independent eight-stage replay passed all 34 expected hashes. This verifies frozen analysis, not fresh raw downloads or independent dataset accuracy. Exact platform differences are a failed hash comparison, not silently waived; a separately documented numeric-tolerance comparison can be added if warranted.

Frozen input classes: KNMI long/daily small scalar archives for stage1; compact monthly station extraction for stage2; physical/monthly and temperature tables for stage3–6; monthly 2D transport calculation cache (132 compressed NPZ files) for stage7; monthly 3D stats/mix arrays (66 each), derived regional mask/density/fixed grids and validation summary for stage8. Full global fields and individual trajectory endpoints are not needed for this replay.

## 3. Optional full raw retrieval and new regeneration

Full regeneration is an explicit, time/disk-intensive separate task. No raw fields were acquired or copied during this handoff. Current original bulk size is about 54.6GB, plus intermediate solver outputs and scratch. Keep sufficient free storage for arrays/cache. Confirm applicable terms and service access first. Original files may be revised upstream; GHCN-M URLs contain latest, exact archive hash must match, and other mutable inputs are similarly checked. Do not accept changes as the historical snapshot.

    python scripts/fetch_data.py --dataset "NOAA NCEI GHCN-M monthly average temperature"
    python scripts/fetch_data.py --fetch --ack-open-meteo-api-terms
    python scripts/fetch_data.py --include-bulk
    # Full acquisition is presently blocked by six disputed historical source identities:
    python scripts/fetch_data.py --include-bulk --fetch --ack-open-meteo-api-terms

The Open-Meteo free hosted endpoint is for noncommercial use and has weighted usage limits; acknowledge its current service terms before any hosted acquisition. The CC BY 4.0 weather data license is separate from API hosting terms. The fetch helper refuses existing mismatched inputs and changed byte count/hash. There are recorded byte counts and measured SHA-256 observations for 519 inputs (493 bulk). Six bulk records have conflicting digest observations and disputed historical byte identity; 513 records have no reported conflicting digest. See [the correction](raw-provenance-discrepancies.md). `fetch_data.py` refuses exact historical acquisition or verification of a selection containing disputed records, and `prepare_full.py --stage-cache` refuses the complete historical raw-stage preparation before writing. A size-only waiver cannot resolve a dispute. The original recorded hashes and separate later observations are available for independent investigation; do not silently prefer either value. Resolve historical identity or create and review a new source lock with independent output comparisons before full regeneration. The verified compact frozen replay remains a separate supported path. Network or provider failures stop rather than substituting sources.

Raw input layout is .cache/raw relative to the repository, and is ignored. The source-only staging helper validates every expected file, extracts precisely four GHCN named members, and copies only a few small duplicate inputs between stage folders; no bulk raw duplication. Prepare once on a clean cache.

    python scripts/prepare_full.py --stage-cache
    python scripts/compile_native.py
    python scripts/verify_native.py

The C export macro is portable; the build helper chooses DLL on Windows, shared library on Linux, dylib on macOS and injects CLIMATE_NATIVE_LIBRARY for the stage wrapper. Windows compilation and synthetic stationary, uniform wind, sign/pressure/terrain/dateline checks passed. Linux/macOS compile/runtime and full raw regeneration are not claimed verified. Compiled artifacts remain ignored.

Run in this dependency order (each command can take time; default per-command timeout four hours, adjust explicitly if warranted). run_full_stage.py prints exact input handoffs and child commands without --run; it checks all annual meteorological files before trajectory wait loops.

    python scripts/run_full_stage.py knmi --run
    python scripts/run_full_stage.py eurobreaks --run
    python scripts/run_full_stage.py physics --run
    python scripts/run_full_stage.py residuals --run
    python scripts/run_full_stage.py structural --run
    python scripts/run_full_stage.py maritime --run
    python scripts/run_full_stage.py transport --run
    python scripts/run_full_stage.py origins --run

First six phases derive station series/physical variables/model results, then transport builds geographic masks and solves 90/45 minute near-surface paths, reconstructs/evaluates model results and wind checks. Origins reuses the derived mask and same station order, runs 3D fields, five six-hourly validation years, monthly aggregation, all scientific comparisons, maps and explorer. Review original per-stage methods and exact replay_manifest.json. Full runs on new upstream files are new scientific results; do not label them identical without actual checks.

## 4. Website regeneration

    python scripts/build_web_data.py --origin-series-dir .cache/raw/origins

For a frozen replay, pass the existing ignored origin replay output directory instead. The generator uses versioned full-precision result tables under analysis/*/results/ and five derived season NPZ files; it validates dimensions, shares, aloft identity, and encoding, then writes deterministic per-station chunks and hash manifest. For a newly regenerated release first review and deliberately promote the new result tables, update the result manifest, provenance, source hashes and claims. Do not mix new arrays with old result tables. Static browser validation and licensing review are separate acceptance checks.
