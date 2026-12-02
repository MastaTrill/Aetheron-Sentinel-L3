// Cloudflare Pages Function: proxies /api/sentinel/* to the Sentinel API.
// Replaces the rewrite the dashboard previously got from vercel.json.
const API_ORIGIN = 'https://api-sentinel-l3.xyz';

export async function onRequest(context) {
  const { request, params } = context;
  const path = Array.isArray(params.path) ? params.path.join('/') : params.path || '';
  const url = new URL(request.url);
  const target = `${API_ORIGIN}/api/sentinel/${path}${url.search}`;

  const headers = new Headers(request.headers);
  headers.delete('host');

  const init = { method: request.method, headers, redirect: 'manual' };
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    init.body = request.body;
    init.duplex = 'half';
  }
  return fetch(target, init);
}
