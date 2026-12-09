//! XCache observational HTTP telemetry. Separate from legacy log ingestion.
//! A request's observed cache status is NOT a per-slice byte attribution.
use serde::Deserialize;
use std::net::IpAddr;

#[derive(Debug, Deserialize, PartialEq, Eq)]
pub struct HttpEvent {
    pub schema_version: u32,
    pub timestamp: String,
    pub request_id: String,
    pub src_address: IpAddr,
    pub src_port: String,
    pub dst_address: IpAddr,
    pub dst_port: String,
    pub upstream_address: String,
    pub host: String,
    pub uri: String,
    pub method: String,
    pub status: u16,
    pub cache_status: String,
    pub body_bytes_sent: u64,
    pub upstream_response_length: String,
    pub request_time: String,
    pub range: String,
}

#[derive(Debug, PartialEq, Eq)]
pub enum ObservedCacheStatus {
    Hit, Miss, Bypass, Expired, Stale, Updating, Revalidated, Unknown,
}

impl HttpEvent {
    pub fn parse(line: &str) -> anyhow::Result<Self> {
        anyhow::ensure!(line.len() <= 64 * 1024, "HTTP event exceeds 64 KiB");
        let event: Self = serde_json::from_str(line)?;
        anyhow::ensure!(event.schema_version == 1, "unsupported event schema");
        anyhow::ensure!(!event.request_id.is_empty() && event.request_id != "-", "missing request ID");
        anyhow::ensure!((100..=599).contains(&event.status), "invalid HTTP status");
        event.src_port.parse::<u16>()?;
        event.dst_port.parse::<u16>()?;
        chrono::DateTime::parse_from_rfc3339(&event.timestamp)?;
        Ok(event)
    }

    pub fn observed_cache_status(&self) -> ObservedCacheStatus {
        use ObservedCacheStatus::*;
        match self.cache_status.as_str() {
            "HIT" => Hit, "MISS" => Miss, "BYPASS" => Bypass,
            "EXPIRED" => Expired, "STALE" => Stale, "UPDATING" => Updating,
            "REVALIDATED" => Revalidated, _ => Unknown,
        }
    }

    /// Nginx can report multiple attempts. Do not equate missing upstream with a CDN IP.
    pub fn upstream_observed(&self) -> Option<&str> {
        let value = self.upstream_address.trim();
        if value.is_empty() || value == "-" { None } else { Some(value) }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn fixture() -> serde_json::Value {
        serde_json::json!({
            "schema_version":1,"timestamp":"2026-01-01T00:00:00+00:00",
            "request_id":"test-id","src_address":"192.0.2.10","src_port":"50000",
            "dst_address":"192.0.2.20","dst_port":"80","upstream_address":"-",
            "host":"cdn.example.test","uri":"/file.bin","method":"GET","status":206,
            "cache_status":"HIT","body_bytes_sent":1048576,
            "upstream_response_length":"-","request_time":"0.042","range":"bytes=0-1048575"
        })
    }
    #[test]
    fn hit_has_no_invented_cdn() {
        let event = HttpEvent::parse(&fixture().to_string()).unwrap();
        assert_eq!(event.observed_cache_status(), ObservedCacheStatus::Hit);
        assert_eq!(event.upstream_observed(), None);
        assert_eq!(event.body_bytes_sent, 1048576);
    }
    #[test]
    fn ipv6_and_retry_list() {
        let mut v = fixture();
        v["src_address"] = serde_json::json!("2001:db8::1");
        v["upstream_address"] = serde_json::json!("[2001:db8::2]:80, 203.0.113.1:80");
        v["cache_status"] = serde_json::json!("MISS");
        let event = HttpEvent::parse(&v.to_string()).unwrap();
        assert!(event.src_address.is_ipv6());
        assert_eq!(event.observed_cache_status(), ObservedCacheStatus::Miss);
        assert!(event.upstream_observed().unwrap().contains(','));
    }
    #[test]
    fn unknown_and_bad_records() {
        let mut v = fixture();
        v["cache_status"] = serde_json::json!("-");
        assert_eq!(HttpEvent::parse(&v.to_string()).unwrap().observed_cache_status(), ObservedCacheStatus::Unknown);
        v["schema_version"] = serde_json::json!(2);
        assert!(HttpEvent::parse(&v.to_string()).is_err());
        assert!(HttpEvent::parse("not json").is_err());
        assert!(HttpEvent::parse(&"x".repeat(65537)).is_err());
    }
}
