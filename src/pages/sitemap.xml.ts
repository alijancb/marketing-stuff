import type { APIRoute } from 'astro';
import { catalog } from '../lib/catalog';
export const GET: APIRoute = ({ site }) => {
  const routes = ['/', '/setup/', '/skills/', '/about/', ...catalog.map(s => `/skills/${s.slug}/`)];
  return new Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + routes.map(route => `<url><loc>${new URL(route, site).href}</loc></url>`).join('') + '</urlset>', { headers: { 'Content-Type': 'application/xml' } });
};
