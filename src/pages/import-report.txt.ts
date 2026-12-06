import fs from 'node:fs';
import type { APIRoute } from 'astro';
export const GET: APIRoute = () => new Response(fs.readFileSync('docs/import-report.md', 'utf8'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
