export type CategoryId =
  | "strategy-gtm"
  | "brand-positioning"
  | "copywriting-content"
  | "social-creators"
  | "paid-ads"
  | "seo-ai-search"
  | "email-lifecycle"
  | "cro-landing-pages"
  | "growth-launches"
  | "analytics-research";

export type SkillRecord = {
  id: string;
  slug: string;
  title: string;
  originalTitle: string;
  summary: string;
  summaryOrigin: "source" | "editorial";
  categories: CategoryId[];
  originalCategories: string[];
  tags: string[];
  aliases: string[];
  author: {
    name: string;
    url: string | null;
    role: "author" | "maintainer" | "publisher" | "unknown";
  };
  listingUrls: string[];
  sourceUrl: string | null;
  repository: {
    url: string;
    owner: string;
    name: string;
    skillPath: string;
    revision: string | null;
    stars: number | null;
    starsCheckedAt: string | null;
  } | null;
  sourceStatus: "available" | "moved" | "unavailable" | "unresolved";
  instructions: {
    availability: "included" | "source-only" | "unavailable";
    localPath: string | null;
    sourceUrl: string | null;
    contentHash: string | null;
  };
  package: {
    kind: "single-file" | "multi-file" | "unknown";
    files: string[] | null;
    requirements: string[];
  };
  installMethods: Array<{
    label: string;
    command: string;
    documentationUrl: string;
    verifiedAt: string;
  }>;
  license: {
    identifier: string | null;
    url: string | null;
    status: "identified" | "unknown";
    redistribution: "permitted" | "not-permitted" | "unresolved";
    noticePaths: string[];
  };
  relationships: Array<{
    kind: "variant-of" | "fork-of" | "replaces";
    targetId: string;
  }>;
  sourceUpdatedAt: string | null;
  checkedAt: string;
};

export type Category = { id: CategoryId; label: string };
