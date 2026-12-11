# XCache Manager — clean rebuild

Upstream: https://github.com/regix1/lancache-manager
Pinned starting commit: `07b150b14f6b6bd5956240cbc87bd7ecc1fcc4dd`.
Preserve upstream history, license (AGPL-3.0), copyright notices and existing functionality. No production deployment until tests pass.

## Implementation milestones

1. Import upstream and establish a reproducible build and CI baseline.
2. Add independent structured Nginx telemetry with rotation-aware, bounded Rust ingestion and durable checkpoints.
3. Implement distinct downstream, upstream, HIT, MISS, MIXED and unknown byte/request metrics; verify slice accounting.
4. Add traffic dashboard, client and destination analytics, object inventory with bounded disk I/O, and read-only APIs.
5. Add optional MikroTik IPFIX and Unbound DNSTAP collectors; distinguish pre/post NAT, DNS redirection and CDN endpoints.
6. Add live flow telemetry, infrastructure health, benchmarks, integration tests, and deployment documentation.

No destructive cache operations by default. Never include credentials, full query strings, or actual customer IP addresses in this public repository. Retain existing upstream services and isolate observability from the cache data path.

## Progress checklist (2026-12-10)

- [x] Bootstrap and targeted Rust telemetry CI (run 48407547689, commit 7614b95).
- [x] Bounded line framing, record offsets, file identity and copytruncate witness helpers.
- [ ] SHA-256 witness (727c83d): implemented; CI verification pending. Digest is not anonymization; identical replacement windows remain undetectable.
- [x] Rust all-target baseline with isolated PostgreSQL and frontend lint/test/build (run 48719659138, commit 33e3b0f).
- [ ] Backend baseline: restore passed in run 48727252460 after the security pin; build failed with CS0246. Restore four missing Logs service source files byte-for-byte from pinned upstream; build/test verification pending. Audit runtime/container versions before release.
- [ ] Full integrated baseline and integration tests.
- [ ] Operational ingestion, bounded queue, transactional PostgreSQL checkpoint, idempotency and retention.
- [ ] Slice accounting and authenticated dashboard/API; object explorer; live flows and IPFIX/NAT.
- [ ] DNSTAP and DNS sync dry-run, validation and rollback.
- [ ] Security, load tests, Compose documentation and verified GHCR manifest/digest.

No production deployment or release readiness is implied by targeted CI.
