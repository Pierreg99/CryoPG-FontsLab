# Autonomous delivery contract / Autonome Auslieferung
Scope: all 100 phases in phases.md. The state ledger and exact commit receipts are authoritative; no assumed successes.

## Sequenced waves
1. Recover FreeBSD dependency setup and run native PKG acceptance. Align toolkit package version to 0.7.0 only after native gate success; recheck modified package candidates.
2. Finish formats and security: TTC fixture (067), sanitizer (069), benchmarks (070), hash lock/SBOM (087), parser isolation (088), bounded fuzz tests (089), threat review (090).
3. Complete native desktop: Windows 013–017/020, RPM 027, macOS 035–040, actual supported runners and signing approvals.
4. Mobile: device and accessibility (046–050), no unverified physical device claims.
5. Game and embedded runtime acceptance (077–080); preserve existing export APIs.
6. Final regression, device evidence, signing and approval (097–100). No publishing or merging without verified gates and approval.

## Capacity and recovery rules
- One active native acceptance target per wave; at most one feature branch update at a time; no force pushes.
- Read current HEAD and actual job receipts before writes; reuse concurrent equivalent work, never overwrite another actor's commit.
- One evidenced failure hypothesis per retry; maximum two correction attempts per wave before marking blocked and recording a resumable checkpoint.
- No additional paid resources or external API calls with cost without authorization. Standard existing CI only; avoid unnecessary duplicate jobs.
- On runner or signing/device blockers, record BLOCKED and proceed to a separate reversible source/test wave when safe. Never convert a missing runtime check into VERIFIED.
- Release remains gated on exact candidate SHA, licensing, native signature requirements and explicit approval.
- At turn end, record current SHA, job IDs, failure fingerprint, next eligible phase, and unresolved blockers. No claim of background work or automatic completion.

DE: Eine native Testetappe gleichzeitig; bei Konflikten neu lesen; maximal zwei gezielte Korrekturversuche je Etappe; fehlende Hardware, Runner oder Freigaben als blockiert kennzeichnen. Qualität und Nachweise vor Menge. Kein ungeprüfter Merge.
