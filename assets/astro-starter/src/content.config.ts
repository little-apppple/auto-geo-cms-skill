import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const site = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './content' }),
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    slug: z.string().optional(),
    module: z.string().default('home'),
    summary: z.string().default(''),
    tags: z.array(z.string()).default([]),
    source: z.string().optional(),
    geoVerified: z.boolean().default(false),
    draft: z.boolean().default(false),
  }),
});

export const collections = { site };
