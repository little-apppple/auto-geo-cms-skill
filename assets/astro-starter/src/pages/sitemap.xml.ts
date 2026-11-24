import { getCollection } from 'astro:content';
import site from '../data/site.json';

export async function GET() {
  const base = site.siteUrl.replace(/\/$/, '');
  const entries = (await getCollection('site')).filter((entry) => !entry.data.draft);
  const moduleUrls = site.modules
    .filter((m) => m.key !== 'home')
    .map((m) => `${base}/${m.key}/`);
  const urls = [
    `${base}/`,
    ...moduleUrls,
    ...entries.map((entry) => `${base}/content/${entry.id}/`),
  ];
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((url) => `  <url><loc>${url}</loc></url>`).join('\n')}\n</urlset>\n`;
  return new Response(xml, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
