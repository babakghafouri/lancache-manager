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
