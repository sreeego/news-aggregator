import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, Article, BriefingItem } from "../api";
import { ReaderModal } from "../components/ReaderModal";
import { useAuth } from "../hooks/useAuth";

export function Briefing() {
  const { user, isLoading: authLoading } = useAuth();
  const [openArticle, setOpenArticle] = useState<Article | null>(null);

  const briefing = useQuery({
    queryKey: ["briefing"],
    queryFn: () => api<BriefingItem[]>("/briefing"),
    enabled: Boolean(user),
  });

  if (authLoading) {
    return (
      <main className="mx-auto max-w-2xl p-6 text-center text-sm text-neutral-500">
        Loading…
      </main>
    );
  }

  if (!user) {
    return (
      <main className="mx-auto max-w-md p-6 text-center">
        <h1 className="mb-2 text-xl font-bold">Daily Briefing</h1>
        <p className="mb-4 text-sm text-neutral-600 dark:text-neutral-400">
          Sign in to get five unread stories tailored to your reading habits.
        </p>
        <Link
          to="/login"
          className="inline-block rounded-md bg-neutral-900 px-4 py-2 text-sm font-medium text-white hover:bg-neutral-700 dark:bg-neutral-100 dark:text-neutral-900 dark:hover:bg-neutral-300"
        >
          Sign in
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <div className="mb-4 flex items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-bold">Daily Briefing</h1>
          <p className="text-xs text-neutral-500 dark:text-neutral-400">
            Five unread stories ranked by freshness and your reading history.
          </p>
        </div>
        <button
          type="button"
          onClick={() => briefing.refetch()}
          disabled={briefing.isFetching}
          className="rounded-md border border-neutral-300 px-3 py-1 text-xs font-medium hover:bg-neutral-100 disabled:opacity-50 dark:border-neutral-700 dark:hover:bg-neutral-800"
        >
          {briefing.isFetching ? "Refreshing…" : "Refresh"}
        </button>
      </div>

      {briefing.isPending && (
        <p className="py-8 text-center text-sm text-neutral-500">
          Preparing your briefing…
        </p>
      )}
      {briefing.isError && (
        <p className="py-8 text-center text-sm text-red-600 dark:text-red-400">
          Couldn’t load your briefing.
        </p>
      )}
      {briefing.data && briefing.data.length === 0 && (
        <p className="py-12 text-center text-sm text-neutral-500">
          You’ve read everything! Check back after new articles arrive.
        </p>
      )}

      <ol className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {briefing.data?.map((item, idx) => (
          <li
            key={item.id}
            className="rounded-xl border border-neutral-200 bg-white p-4 dark:border-neutral-800 dark:bg-neutral-900"
          >
            <button
              type="button"
              onClick={() => setOpenArticle(item)}
              className="block w-full text-left"
            >
              <span className="text-xs font-medium text-neutral-400">
                #{idx + 1} · {item.source}
              </span>
              <h2 className="mt-1 text-lg leading-snug font-semibold text-neutral-900 hover:underline dark:text-neutral-100">
                {item.title}
              </h2>
              <p className="mt-1.5 text-sm leading-relaxed text-neutral-600 dark:text-neutral-300">
                {item.line}
              </p>
            </button>
          </li>
        ))}
      </ol>

      {openArticle && (
        <ReaderModal
          key={openArticle.id}
          article={openArticle}
          onClose={() => setOpenArticle(null)}
        />
      )}
    </main>
  );
}
