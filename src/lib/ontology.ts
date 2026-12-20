// Season 2, "Ontology is all about domain knowledge": thirty short posts. Three start the season
// (what an ontology is, why it matters for AI now, and the full Store 014 ontology on one page), one
// takes a technical detour through the same ontology in open standards, ten take Season 1's problems
// in retail, logistics and payments and show the part of the ontology that solves each, one puts the whole map
// back together for a reader new to ontology, and six put it
// together: an opening note, what a machine can learn from the records (domain knowledge and KPIs), what a knowledge layer is
// and how an AI uses each part, the whole experiment for practitioners, how to choose the model and the tool,
// and the last step, writing down how the business works. Nine more, "Making it say no record", show how Store 014's answers are made repeatable and honest, and the last takes the refusal test to real records from two industries. The plan lists every post in reading order, so the season
// page can show the posts still to come and a post's header can say "Retail: 1 of 4" before the rest
// are out. A post joins the plan by its slug; its front matter names its part (src/lib/series.ts).
// The ontology itself, its things, links, rules and what each record sees, is src/data/ontology.json.

export const ON_SEASON = { number: 2, name: 'Ontology is all about domain knowledge', short: 'Ontology' } as const;

export type OnPartId = 'on-start' | 'on-detour' | 'on-retail' | 'on-logistics' | 'on-payments' | 'on-recap' | 'on-together' | 'on-honest';

export interface OnPost {
  /** The post's number in the season, 1 to 30. */
  n: number;
  slug: string;
  title: string;
  part: OnPartId;
  /** One line for the season page. */
  note?: string;
  /** For a problem post: the Season 1 KPIs it solves (ids in src/lib/kpis.ts). */
  solves?: string[];
  /** The ontology's rules the post explains (numbers in src/data/ontology.json). */
  rules?: number[];
}

export const ON_POSTS: OnPost[] = [
  { n: 1, slug: 'what-is-an-ontology', title: 'What is an ontology?', part: 'on-start', note: 'Things, links and rules: the language of a business, written down so a machine can use it.' },
  { n: 2, slug: 'why-ontology-matters', title: 'Why does an ontology matter for AI now?', part: 'on-start', note: 'The 2026 evidence: a page of domain knowledge beat a change of model.' },
  { n: 3, slug: 'store-014-ontology', title: 'The Store 014 ontology, in full', part: 'on-start', note: 'Twenty-two things, their links, twelve rules and what each record sees, on one page.', rules: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] },
  { n: 4, slug: 'ontology-in-open-standards', title: 'The Store 014 ontology in RDF, OWL and SHACL', part: 'on-detour', note: 'For practitioners: the ontology as files in open standards, read by open-source tools in Python, JavaScript, Rust and Java.' },
  { n: 5, slug: 'stock-has-a-place', title: 'Stock has a place', part: 'on-retail', solves: ['osa', 'days-of-supply', 'ira'], rules: [1, 2] },
  { n: 6, slug: 'demand-is-not-sales', title: 'Demand is not sales', part: 'on-retail', solves: ['lfl', 'lost-sales', 'forecast'], rules: [2, 3, 4] },
  { n: 7, slug: 'a-correction-needs-a-reason', title: 'A correction needs a reason', part: 'on-retail', solves: ['shrink'], rules: [5] },
  { n: 8, slug: 'waste-and-the-empty-shelf', title: 'Waste and the empty shelf are one decision', part: 'on-retail', solves: ['fresh-waste'], rules: [6] },
  { n: 9, slug: 'an-item-is-the-pack', title: 'An item is the pack, not the slot', part: 'on-logistics', solves: ['pick-accuracy', 'fill-rate', 'otif'], rules: [7] },
  { n: 10, slug: 'a-delivery-ends-on-the-shelf', title: 'A delivery ends on the shelf', part: 'on-logistics', solves: ['on-time', 'otif'], rules: [8] },
  { n: 11, slug: 'four-corrections-one-mistake', title: 'Four corrections, one mistake', part: 'on-logistics', solves: ['net-adjustments'], rules: [5] },
  { n: 12, slug: 'a-payment-has-three-witnesses', title: 'A payment has three witnesses', part: 'on-payments', solves: ['success-rate', 'technical-declines'], rules: [9] },
  { n: 13, slug: 'one-bill-one-payment', title: 'One bill, one payment', part: 'on-payments', solves: ['charged-twice', 'match-rate'], rules: [10] },
  { n: 14, slug: 'the-refund-clock', title: 'The refund clock starts at the debit', part: 'on-payments', solves: ['refund-tat'], rules: [11] },
  { n: 15, slug: 'the-whole-map', title: 'The whole map', part: 'on-recap', note: 'The pieces of the ontology graph from every post so far, put back together, and what each one fixed.' },
  { n: 16, slug: 'learning-ontology-through-ai', title: "Learning Ontology through AI", part: 'on-together', note: 'Why I am still learning what ontology means, and the five parts that follow.' },
  { n: 17, slug: 'what-would-a-machine-draft', title: "Learning Ontology through AI - Part 1 – Can a machine (AI) learn a business from its records (data in tables)", part: 'on-together', note: "NVIDIA's Auto-Ontology named most of what Store 014's records hold, and missed what the KPIs needed most: the shopper who walks away." },
  { n: 18, slug: 'does-written-down-knowledge-help', title: "Learning Ontology through AI - Part 2: What is a knowledge layer, and how does an AI use it?", part: 'on-together', note: 'The written-down knowledge of a business – words, records, KPIs, rules and worked examples – and what an AI does with each part.' },
  { n: 19, slug: 'start-a-domain-ontology', title: "Learning Ontology through AI - Part 3: The last step is yours (business knowledge documented by the business user)", part: 'on-together', note: 'Know your KPIs, let a machine draft, choose a strong enough model – then the step only people can do, and where to begin on Monday.', rules: [12] },
  { n: 20, slug: 'the-auto-ontology-experiment-in-full', title: "Learning Ontology through AI - Part 4: The knowledge-layer experiment, in full (a long one for practitioners)", part: 'on-together', note: 'For practitioners: every run, the knowledge layer as it went in, fourteen models read answer by answer, and the tools compared.' },
  { n: 21, slug: 'ontology-tools-in-the-market', title: "Learning Ontology through AI - Part 5: How to choose the right AI model and knowledge tool", part: 'on-together', note: 'Fourteen models, the same four questions: what to test before you trust a model, and what to ask of the tools.' },
  { n: 22, slug: 'same-question-same-answer', title: 'Same question, same answer, every time', part: 'on-honest', note: 'In plain words: the result, the nine stages it took to get there and what each one taught us.' },
  { n: 23, slug: 'why-five-layers', title: 'Five layers, and why each one stops a different wrong answer', part: 'on-honest', note: 'In plain words: the data model, the semantic layer, the ontology, the knowledge layer and the refusal, with a Store 014 example for each.' },
  { n: 24, slug: 'one-kpi-four-numbers', title: 'One KPI, four numbers', part: 'on-honest', note: 'In plain words: why one KPI can be quoted four ways, how a metric is defined once, and where each KPI goes blind.' },
  { n: 25, slug: 'what-the-records-cannot-tell-you', title: 'What the records cannot tell you', part: 'on-honest', note: 'In plain words: the 63 questions the records cannot answer, how a test run teaches the system, and the lost-sales case.' },
  { n: 26, slug: 'which-ai-model-for-which-job', title: 'Which AI model for which job', part: 'on-honest', note: 'In plain words: four benchmarks of AI models, and why a model may draft and reword while code checks and a person approves.' },
  { n: 27, slug: 'same-question-same-answer-how-it-is-built', title: 'Same question, same answer: how it is built and checked', part: 'on-honest', note: 'For engineers: the architecture and technologies, where AI is used and which models when, the answer path, the plan cache, the repeatability tests, approvals and limits.' },
  { n: 28, slug: 'same-question-same-answer-the-steps-in-detail', title: 'Same question, same answer: the technical steps in detail', part: 'on-honest', note: 'For engineers, part two: how each layer is built, the planner, the plan cache, the benchmark harness, the blind checks, and what continuous integration does and does not test.' },
  { n: 29, slug: 'does-the-ontology-format-matter', title: 'Does the ontology format matter?', part: 'on-honest', note: 'In plain words: six ways of writing down what data means, 54 AI-agent runs on 56 trap questions, and what actually decided whether the AI told the truth.' },
  { n: 30, slug: 'made-up-answers-on-real-data', title: 'Will an AI make up answers on real industry data?', part: 'on-honest', note: 'In plain words: the refusal test repeated on real records from oil wells and a factory, six AI models, and which ones made up answers.' },
];

export const ON_POST_COUNT = ON_POSTS.length;

/** A post's place in the plan, by slug. */
export const onPost = (slug: string | undefined) => ON_POSTS.find((p) => p.slug === slug);

/** A post's place within its part, and the part's size in the plan. */
export function onPlaceInPart(slug: string | undefined): { i: number; of: number } | undefined {
  const p = onPost(slug);
  if (!p) return undefined;
  const inPart = ON_POSTS.filter((x) => x.part === p.part);
  return { i: inPart.findIndex((x) => x.slug === p.slug) + 1, of: inPart.length };
}
