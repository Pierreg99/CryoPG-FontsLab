# Font security threat model / Bedrohungsmodell
Status: engineering self-review and test plan, not an independent security audit.

| Surface / Angriffsfläche | Threat / Risiko | Control and gate / Kontrolle | Residual risk / Restrisiko |
|---|---|---|---|
| Untrusted font metadata | malformed tables, parser crash, memory/CPU exhaustion | bounded input; optional Linux Docker parser; live cgroup/UID/read-only/network/capability probes; stdout/time cutoff and cleanup | kernel/container escapes, parser vulnerabilities, untested systems |
| Font conversion and OTS | malicious decompression, resource exhaustion, table rewriting | size and time checks, native OTS positive/negative test, no overwrite | host conversion and OTS are not contained by the metadata sandbox |
| Font installation/export | changed content, collisions, licensing | content hash, exclusive output, explicit license confirmation | local race conditions, font rendering trust, package signing |
| Browser FontFace | malformed font reaching browser parser | local only, size bounds, no upload by application | browser vulnerabilities; not screened by OTS by default |
| Runtime Python dependencies | altered wheel or resolution | exact platform lock, SHA-256 replay, corrupted hash rejection, SBOM wheel hashes | build tools, other architectures, native libraries and OS image not locked |
| CI/build artifacts | runner compromise, mutable actions/images, cache poisoning | exact SHA receipts, restricted permissions, verify artifact digest | no independently verified provenance, action/image digest pinning or full native SBOM |
| Native packages | untrusted installer, wrong permissions, signing | isolated acceptance, test keys, no automatic release | production signatures and device/OS gates open |

## Acceptance and stop conditions
One scoped failure hypothesis per retry, two attempts maximum. Actual CI receipt must distinguish rejection (worker exit 2) from a crash, timeout or policy failure. The mutation suite uses a fixed seed and 36 structural/8 isolated cases; it is not libFuzzer, AFL, coverage analysis or an exhaustive security proof. No public release until license, signing, native devices and independent review are resolved.

DE: Dieses interne Modell dokumentiert Bedrohungen, Kontrollen und verbleibende Risiken. Es ersetzt keine externe Sicherheitsprüfung. Die Docker-Abnahme betrifft nur Metadaten; Konvertierung, OTS und Browser bleiben separate Vertrauensgrenzen.

## Observed security checkpoint
PR #15 a0a59ed passed both live policy probes and deterministic mutation reports (36 structural / 8 isolated, five expected rejections and three accepted). Report hashes match across runs; no crash/timeout in that bounded corpus. Both immutable runtime replays passed. These are scoped receipts, not an independent audit. Pip/build backend/base image and native package dependencies are not fully locked; coverage-guided fuzz and isolation for conversion/OTS/browser remain unverified. Next independent native work: generated RPM package acceptance, without publishing or trusting unsigned production artifacts.

Build security extension candidate: pin build frontend/backend wheels, offline clean builds and exact artifact comparison; separate build SBOM. Known residuals include trust in bootstrap, PyPI publication authenticity, native toolchain/base-image locks, full dependency/advisory inventory and cross-runner reproducibility. Coverage-guided Python campaigns use explicit expected rejection exceptions; unexpected failures abort the job. No independent audit or coverage guarantee for native extensions.
