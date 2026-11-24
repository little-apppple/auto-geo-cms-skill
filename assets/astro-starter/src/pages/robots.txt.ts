import site from '../data/site.json';

export function GET() {
  const body = [
    'User-agent: *',
    'Allow: /',
    '',
    'User-agent: GPTBot',
    'Allow: /',
    '',
    'User-agent: ClaudeBot',
    'Allow: /',
    '',
    'User-agent: PerplexityBot',
    'Allow: /',
    '',
    'User-agent: Baiduspider',
    'Allow: /',
    '',
    'User-agent: Bytespider',
    'Allow: /',
    '',
    'User-agent: Applebot',
    'Allow: /',
    '',
    site.siteUrl ? `Sitemap: ${site.siteUrl.replace(/\/$/, '')}/sitemap.xml` : '',
  ].filter((line) => line !== undefined).join('\n');
  return new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}
