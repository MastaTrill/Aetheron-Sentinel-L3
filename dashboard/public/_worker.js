// Cloudflare Pages advanced-mode worker for the Sentinel dashboard.
// Runs ahead of static-asset serving on every request: requests under
// /api/sentinel/ are proxied to the Sentinel API; everything else is
// served from the Pages asset store (which applies _redirects, so the
// SPA fallback and the /sentinel/ asset mapping keep working).
const UPSTREAM = 'https://api.aetrs.com';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/sentinel' || url.pathname.startsWith('/api/sentinel/')) {
      const rest = url.pathname.slice('/api/sentinel'.length) || '/';
      const target = UPSTREAM + '/api' + rest + url.search;
      const headers = new Headers(request.headers);
      headers.delete('host');
      const init = { method: request.method, headers, redirect: 'manual' };
      if (request.method !== 'GET' && request.method !== 'HEAD') {
        init.body = request.body;
      }
      return fetch(target, init);
    }
    return env.ASSETS.fetch(request);
  },
};
