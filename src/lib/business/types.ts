export type WebsiteSource = {
  id: string;
  url: string;
  title: string;
  description: string;
  headings: string[];
  text: string;
  retrievedAt: string;
};
export type Evidence = { sourceId: string; quote: string };
export type BusinessFact = {
  key: 'summary' | 'audience' | 'offer' | 'pricing';
  label: string;
  value: string;
  kind: 'observed' | 'inferred' | 'unknown';
  evidence: Evidence[];
};
export type BusinessResearch = {
  website: string;
  name: string;
  facts: BusinessFact[];
  sources: WebsiteSource[];
  socialLinks: string[];
  method: 'website' | 'ai';
  warnings: string[];
};
export type BusinessContext = BusinessResearch & {
  id: string;
  createdAt: string;
  updatedAt: string;
  revision: number;
  notes: string;
  notesUpdatedAt?: string;
};
export type CrawlResult = {
  website: string;
  name: string;
  sources: WebsiteSource[];
  socialLinks: string[];
  warnings: string[];
};
