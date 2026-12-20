import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const posts = defineCollection({
  loader: glob({ pattern: '**/*.{md,mdx}', base: './src/content/posts' }),
  schema: z.object({
    title: z.string(),
    /** Overrides the line above the title, which otherwise comes from the post's part. */
    domain: z.string().optional(),
    /** The part of the series the post belongs to (src/lib/series.ts): Store 014's parts, then Season 2's (ontology), then the Oil & Gas season's. */
    part: z.enum(['start', 'shelf', 'truck', 'money', 'together', 'on-start', 'on-detour', 'on-retail', 'on-logistics', 'on-payments', 'on-recap', 'on-together', 'on-honest', 'og-start', 'well', 'pipe', 'refinery', 'og-together']).optional(),
    /** For a KPI post: the KPI's id in src/lib/kpis.ts. */
    kpi: z.string().optional(),
    description: z.string(),
    order: z.number(),
    slug: z.string(),
    /** The post's section of the demo page, if it has one. */
    demoAnchor: z.string().optional(),
    /** What the system records. Shown in the record voice. Optional for posts that explain rather
     *  than measure (Season 2's opening posts); a post has both lines or neither. */
    record: z.string().optional(),
    /** What actually happened. */
    reality: z.string().optional(),
    author: z.string().default('Vinayak'),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    draft: z.boolean().default(false),
    /** Path under public/ for the link-preview image. */
    image: z.string(),
    // Outline fields, used only while a post is a draft.
    personas: z.array(z.object({ name: z.string(), role: z.string() })).optional(),
    kpis: z.array(z.string()).optional(),
    learningPath: z.array(z.string()).optional(),
  }).refine((d) => Boolean(d.record) === Boolean(d.reality), {
    message: 'Post must define both record and reality, or neither',
  }),
});

/** Technical companions: the practitioner's version of a post, at /<post>/technical/. */
const companions = defineCollection({
  loader: glob({ pattern: '**/*.{md,mdx}', base: './src/content/companions' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    /** The slug of the post this companion belongs to. */
    post: z.string(),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    /** Path under public/ for the notebook, e.g. 'notebooks/retail.ipynb'. */
    notebook: z.string().optional(),
    image: z.string().optional(),
  }),
});

export const collections = { posts, companions };
