import { useEffect, useRef } from "react";
import { Article, Category } from "../api";
import { useFeed } from "../hooks/useFeed";
import { ArticleCard } from "./ArticleCard";

export function Feed({
  category,
  onOpen,
}: {
  category: Category;
  onOpen: (a: Article) => void;
}) {
  const feed = useFeed(category);
  const sentinel = useRef<HTMLDivElement>(null);
  const { hasNextPage, isFetchingNextPage, isError, fetchNextPage } = feed;

  useEffect(() => {
    const el = sentinel.current;
    if (!el || !hasNextPage || isFetchingNextPage || isError) return;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) fetchNextPage();
      },
      { rootMargin: "600px" }, // load before hitting the bottom
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [hasNextPage, isFetchingNextPage, isError, fetchNextPage]);

  if (feed.isPending) {
    return (
      <main className="mx-auto max-w-6xl p-6 text-center text-sm text-neutral-500">
        Loading feed…
      </main>
    );
  }

  const items = feed.data?.pages.flatMap((p) => p.items) ?? [];

  return (
    <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
        {items.map((article) => (
          <ArticleCard key={article.id} article={article} onOpen={onOpen} />
        ))}
      </div>

      {!items.length && !isError && (
        <p className="py-12 text-center text-sm text-neutral-500">
          No articles yet. Seed the database or wait for ingestion to run.
        </p>
      )}

      {isError && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-center text-sm text-red-700 dark:border-red-900/50 dark:bg-red-950/30 dark:text-red-300">
          <p className="mb-2">Couldn’t load articles.</p>
          <button
            type="button"
            onClick={() => feed.refetch()}
            className="rounded border border-red-300 px-3 py-1 font-medium hover:bg-red-100 dark:border-red-800 dark:hover:bg-red-900/40"
          >
            Retry
          </button>
        </div>
      )}

      <div ref={sentinel} />

      {isFetchingNextPage && (
        <p className="py-4 text-center text-sm text-neutral-500">
          Loading more…
        </p>
      )}
      {!hasNextPage && items.length > 0 && !isError && (
        <p className="py-6 text-center text-xs text-neutral-400">
          You’re all caught up.
        </p>
      )}
    </main>
  );
}
