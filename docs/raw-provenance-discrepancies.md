# Source-byte provenance correction — 28 December 2026

The original release recorded 519 source files (493 bulk NetCDF files) with exact byte counts and measured SHA-256 observations. A subsequent independent verification reported conflicting digests for six bulk inputs, even though their recorded size and modification time were unchanged. This means those six cannot be certified as the exact historical bytes used by the original computations. The other 513 records (487 bulk) had no reported conflicting digest in that recheck; this does not guarantee historical provider availability.

The first recorded digest remains in `data_sources.json` under `sha256`; it is not silently replaced. The separate `later_observed_sha256` is evidence of a conflicting observation, not an accepted replacement. Neither value should be treated as conclusive historical provenance for a disputed record. No cause of the discrepancies has been established.

| Relative retrieval path | Bytes | First reported SHA-256 | Different later SHA-256 observation |
|---|---:|---|---|
| `transport/u1988.nc` | 52,308,420 | `60a78afc2c4c9e6fb491457c1dd8fb77d27143f73de25011ee758414a799d035` | `51f36f720c6192e05ebe2be6a1647e60d5fa4552596c30246d773ef13ffc21bb` |
| `origins/vwnd.1966.nc` | 171,717,790 | `6b94d6596766f13c00bead17296d0da6e97b19ccc426d5fb5085a230d5a6fe1b` | `4bc1e2ce2cf90da4cd3f6d778e757105356dc3b488493f3f07d34656e4e220a9` |
| `origins/air.1971.nc` | 107,245,907 | `16d3313973cd3e9989c775950d71e7c1b687077c0c32209095e7609b8042a7ac` | `28fa9a819368a9d40c2497a09d2c1999e1f1a19f5d4b1df426806753d930a427` |
| `origins/vwnd.2021.nc` | 160,033,171 | `56ded59d6e312a32571cd3c23c626d807fc017be335e35d6eb0e77752279b69a` | `a4913621ccb31e14399d538514a480a4238a1f3210c8b11d6b170bbcbf78c890` |
| `origins/vwnd.2024.nc` | 159,583,174 | `9e34d5024a5c6abb3ba4c80cd6069d73740c96a67b96862052d1ae4225a802e5` | `ea23ccb7bb2006abe1b20ce17d2b16bde32586e5965b6213597d2875dcf51c44` |
| `origins/six.uwnd.2014.nc` | 563,088,231 | `5826b61977896c30427e27096852c77139f0e48d8382eefff103eb14b3bc549c` | `a717c0f7a30a8e31e388d22f79d399a6735cdba296a0d2fa955525ae50f01b55` |

`transport/u1988.nc`: one later read differed, followed by six independent reads matching the first digest. The five other listed files consistently produced their differing later digests in subsequent reads. Equal byte counts or modification times do not decide between the conflicting observations. The provenance issue remains open; no raw records are distributed.

The derived scientific outputs, web-data payloads, and previously verified compact frozen replay are unchanged. The retained replay establishes reproducibility of the frozen computation against its own inputs, not an independent full raw-input replay. The ordinary full raw acquisition/staging proof now refuses disputed records. Resolving historical byte identity or establishing a new explicitly revised source snapshot is a separate task, and any newly recomputed outputs must be independently compared before release.

## Current official provider response evidence (28 December 2026)

A limited follow-up streamed two current official NOAA HTTPS objects without persisting raw responses. Both returned HTTP 200, exact byte counts and stable HTTP validators. These are current provider observations, **not historical-source identity proof**.

| Relative retrieval path | HTTP | Bytes | Current official provider SHA-256 | ETag | Last-Modified (UTC) |
|---|---:|---:|---|---|---|
| `transport/u1988.nc` | 200 | 52,308,420 | `60a78afc2c4c9e6fb491457c1dd8fb77d27143f73de25011ee758414a799d035` | `31e29c4-5f54f7875c568` | 2023-02-22 20:09:15Z |
| `origins/six.uwnd.2014.nc` | 200 | 563,088,231 | `a717c0f7a30a8e31e388d22f79d399a6735cdba296a0d2fa955525ae50f01b55` | `21900b67-5f49a1390406d` | 2023-02-13 19:44:33Z |

The first current-provider response matches the first reported digest and six subsequent local reads of `transport/u1988.nc`, but not its differing interim digest. The second matches the later differing local observation for `origins/six.uwnd.2014.nc`, not its first reported digest. Four other official HEAD requests timed out; no follow-up GET was performed for those four, so current provider bytes remain unverified. A timeout does not establish permanent unavailability.

Neither stable validators nor matching current bytes establish exactly what the original analysis read. All six historical identity flags, both sets of measured digests, the fail-closed historical raw-replay guard and derived-output checks remain unchanged. Current source recoverability may change again; verify bytes before reuse.
