import type { APIRoute } from 'astro';
import { manifest } from '../lib/catalog';
export const GET: APIRoute = () => new Response(JSON.stringify(manifest, null, 2), { headers: { 'Content-Type': 'application/json' } });
