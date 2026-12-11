CREATE DATABASE IF NOT EXISTS analytics;
CREATE TABLE IF NOT EXISTS analytics.traffic
(
    ts DateTime64(3, 'UTC'),
    event_id UUID,
    ingest_seq UInt64,
    cache_id LowCardinality(String),
    client_ip String,
    subnet String,
    method LowCardinality(String),
    path String,
    http_status UInt16,
    bytes UInt64,
    cache_status LowCardinality(String),
    host String,
    service LowCardinality(String),
    country LowCardinality(String),
    region LowCardinality(String),
    city LowCardinality(String),
    asn UInt32,
    isp LowCardinality(String),
    request_time Nullable(Float64),
    INDEX seq_idx ingest_seq TYPE minmax GRANULARITY 4,
    INDEX ip_idx client_ip TYPE bloom_filter(0.01) GRANULARITY 4
)
ENGINE = ReplacingMergeTree
PARTITION BY toYYYYMM(ts)
ORDER BY (ts, event_id)
TTL toDateTime(ts) + INTERVAL 90 DAY DELETE
SETTINGS index_granularity = 8192, non_replicated_deduplication_window = 1000;
