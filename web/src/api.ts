export const CATEGORIES = ["all", "tech", "finance", "global", "sports"] as const;
export type Category = (typeof CATEGORIES)[number];

export function isCategory(value: string | null): value is Category {
  return value !== null && (CATEGORIES as readonly string[]).includes(value);
}

export interface Article {
  id: string;
  title: string;
  description?: string;
  imageUrl?: string;
  source: string;
  provider?: string;
  url: string;
  categories: string[];
  publishedAt: string;
}

export interface FullArticle extends Article {
  content: string;
  complete: boolean;
}

export interface FeedPage {
  items: Article[];
  nextCursor: string | null;
}

export interface LibraryItem extends Article {
  savedAt?: string;
  readAt?: string;
}

export interface BriefingItem extends Article {
  line: string;
}

export interface User {
  id: string;
  email: string;
}

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const res = await fetch(`/api${path}`, {
    method,
    credentials: "include",
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = (await res.json()) as { detail?: string };
      if (typeof data?.detail === "string") message = data.detail;
    } catch {
      // keep default status message
    }
    throw new ApiError(res.status, message);
  }

  const text = await res.text();
  return (text ? JSON.parse(text) : null) as T;
}
