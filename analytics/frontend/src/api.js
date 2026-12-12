export async function get(path, params = {}, signal) {
    const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== '' && v != null));
    const r = await fetch('/api/'+path+'?'+q, { signal, cache: 'no-store', credentials: 'same-origin' });
    if (!r.ok) throw new Error('خطا در دریافت اطلاعات ('+r.status+')');
    return r.json();
}
export function liveURL(params) {
    const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v));
    return (location.protocol === 'https:' ? 'wss:' : 'ws:')+'//'+location.host+'/api/live?'+q;
}

export function telemetryURL(params = {}) {
    const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== '' && v != null));
    return (location.protocol === 'https:' ? 'wss:' : 'ws:')+'//'+location.host+'/api/telemetry?'+q;
}
