import { getCollection } from 'astro:content';
import site from '../data/site.json';

export async function GET() {
  const entries = (await getCollection('site'))
    .filter((entry) => !entry.data.draft)
    .sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());
  const lines = [
    `# ${site.name}`,
    '',
    `> ${site.hero.lead}`,
    '',
    '## 页面索引',
    '',
    ...entries.map((entry) => `- [${entry.data.title}](${site.siteUrl.replace(/\/$/, '')}/content/${entry.id}/): ${entry.data.summary || entry.data.title}`),
    '',
    '## 联系方式',
    '',
    `- 电话: ${site.contact.phone}`,
    `- 邮箱: ${site.contact.email}`,
  ];
  return new Response(lines.join('\n'), { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}
