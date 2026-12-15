import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, Article, LibraryItem } from "../api";
import { ReaderModal } from "../components/ReaderModal";
import { useAuth } from "../hooks/useAuth";

type Tab = "bookmarks" | "history";

export function Library() {
  const { user, isLoading: authLoading } = useAuth();
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<Tab>("bookmarks");
  const [openArticle, setOpenArticle] = useState<Article | null>(null);

  const bookmarks = useQuery({
    queryKey: ["bookmarks"],
    queryFn: () => api<LibraryItem[]>("/bookmarks"),
    enabled: Boolean(user),
  });

  const history = useQuery({
    queryKey: ["history"],
    queryFn: () => api<LibraryItem[]>("/history"),
    enabled: Boolean(user),
  });

  const removeBookmark = useMutation({
    mutationFn: (id: string) => api<void>(`/bookmarks/${id}`, "DELETE"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["bookmarks"] }),
  });

  const removeHistoryItem = useMutation({
    mutationFn: (id: string) => api<void>(`/history/${id}`, "DELETE"),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["history"] });
      queryClient.invalidateQueries({ queryKey: ["briefing"] });
    },
  });

  const clearHistory = useMutation({
    mutationFn: () => api<void>("/history", "DELETE"),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["history"] });
      queryClient.invalidateQueries({ queryKey: ["briefing"] });
    },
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
        <h1 className="mb-2 text-xl font-bold">Your Library</h1>
        <p className="mb-4 text-sm text-neutral-600 dark:text-neutral-400">
          Sign in to access your saved bookmarks and reading history.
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

  const activeQuery = tab === "bookmarks" ? bookmarks : history;
  const items = activeQuery.data ?? [];

  return (
    <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-neutral-200 pb-3 dark:border-neutral-800">
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setTab("bookmarks")}
            className={`rounded-full px-3.5 py-1 text-sm ${
              tab === "bookmarks"
                ? "bg-neutral-900 font-medium text-white dark:bg-neutral-100 dark:text-neutral-900"
                : "text-neutral-600 hover:bg-neutral-100 dark:text-neutral-400 dark:hover:bg-neutral-800"
            }`}
          >
            Bookmarks ({bookmarks.data?.length ?? 0})
          </button>
          <button
            type="button"
            onClick={() => setTab("history")}
            className={`rounded-full px-3.5 py-1 text-sm ${
              tab === "history"
                ? "bg-neutral-900 font-medium text-white dark:bg-neutral-100 dark:text-neutral-900"
                : "text-neutral-600 hover:bg-neutral-100 dark:text-neutral-400 dark:hover:bg-neutral-800"
            }`}
          >
            History ({history.data?.length ?? 0})
          </button>
        </div>

        {tab === "history" && items.length > 0 && (
          <button
            type="button"
            onClick={() => clearHistory.mutate()}
            disabled={clearHistory.isPending}
            className="rounded-md border border-red-300 px-3 py-1 text-xs font-medium text-red-700 hover:bg-red-50 disabled:opacity-50 dark:border-red-900 dark:text-red-400 dark:hover:bg-red-950/30"
          >
            {clearHistory.isPending ? "Clearing…" : "Clear history"}
          </button>
        )}
      </div>

      {activeQuery.isPending && (
        <p className="py-8 text-center text-sm text-neutral-500">Loading…</p>
      )}
      {activeQuery.isError && (
        <p className="py-8 text-center text-sm text-red-600 dark:text-red-400">
          Couldn’t load {tab}.
        </p>
      )}

      {!activeQuery.isPending && !activeQuery.isError && items.length === 0 && (
        <p className="py-12 text-center text-sm text-neutral-500">
          {tab === "bookmarks"
            ? "No bookmarks yet. Open an article to save it."
            : "No reading history yet."}
        </p>
      )}

      <ul className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {items.map((item) => {
          const stamp = tab === "bookmarks" ? item.savedAt : item.readAt;
          return (
            <li
              key={item.id}
              className="flex items-start justify-between gap-3 rounded-xl border border-neutral-200 bg-white p-4 dark:border-neutral-800 dark:bg-neutral-900"
            >
              <button
                type="button"
                onClick={() => setOpenArticle(item)}
                className="flex-1 text-left"
              >
                <h2 className="font-semibold text-neutral-900 hover:underline dark:text-neutral-100">
                  {item.title}
                </h2>
                <p className="mt-1 text-xs text-neutral-500 dark:text-neutral-400">
                  {item.source}
                  {stamp ? ` · ${new Date(stamp).toLocaleString()}` : ""}
                </p>
              </button>

              <button
                type="button"
                onClick={() =>
                  tab === "bookmarks"
                    ? removeBookmark.mutate(item.id)
                    : removeHistoryItem.mutate(item.id)
                }
                disabled={removeBookmark.isPending || removeHistoryItem.isPending}
                className="shrink-0 rounded-md border border-neutral-300 px-2.5 py-1 text-xs text-neutral-600 hover:bg-neutral-100 disabled:opacity-50 dark:border-neutral-700 dark:text-neutral-400 dark:hover:bg-neutral-800"
              >
                Remove
              </button>
            </li>
          );
        })}
      </ul>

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
