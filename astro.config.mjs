import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import node from '@astrojs/node';
const site = new URL(process.env.SITE_URL || 'https://stuff.marketing');

export default defineConfig({
  site: site.href,
  security: { allowedDomains: [
    { hostname: site.hostname, protocol: site.protocol.slice(0, -1), port: site.port },
    { hostname: '127.0.0.1', protocol: 'http' },
    { hostname: 'localhost', protocol: 'http' },
  ] },
  output: 'static',
  adapter: node({ mode: 'standalone' }),
  trailingSlash: 'always',
  integrations: [react()],
  devToolbar: { enabled: false },
});
