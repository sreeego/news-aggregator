import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { api, ApiError, Article, FullArticle, LibraryItem } from "../api";
import { useAuth } from "../hooks/useAuth";
import { AskPanel } from "./AskPanel";

export function ReaderModal({
  article,
  onClose,
}: {
  article: Article;
  onClose: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  const queryClient = useQueryClient();
  const { user } = useAuth();

  useEffect(() => {
    const dialog = ref.current;
    if (dialog && !dialog.open) dialog.showModal();
  }, []);

  const full = useQuery({
    queryKey: ["article", article.id],
    queryFn: () => api<FullArticle>(`/articles/${article.id}`),
  });

  const bookmarksQuery = useQuery({
    queryKey: ["bookmarks"],
    queryFn: () => api<LibraryItem[]>("/bookmarks"),
    enabled: Boolean(user),
  });

  const isBookmarked =
    bookmarksQuery.data?.some((b) => b.id === article.id) ?? false;

  const toggleBookmark = useMutation({
    mutationFn: () =>
      isBookmarked
        ? api<void>(`/bookmarks/${article.id}`, "DELETE")
        : api<void>(`/bookmarks/${article.id}`, "PUT"),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["bookmarks"] });
    },
  });

  const addHistory = useMutation({
    mutationFn: () => api<void>(`/history/${article.id}`, "PUT"),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["history"] });
      queryClient.invalidateQueries({ queryKey: ["briefing"] });
    },
  });

  const authError =
    (toggleBookmark.error instanceof ApiError && toggleBookmark.error.status === 401) ||
    (addHistory.error instanceof ApiError && addHistory.error.status === 401);

  return (
    <dialog
      ref={ref}
      onClose={onClose}
      onClick={(e) => {
        if (e.target === ref.current) ref.current?.close();
      }}
      className="m-auto max-h-[90vh] w-[calc(100%-2rem)] max-w-3xl overflow-y-auto rounded-2xl border border-neutral-200 bg-white p-0 text-neutral-900 shadow-2xl dark:border-neutral-800 dark:bg-neutral-900 dark:text-neutral-100"
    >
      <div className="p-6">
      <div className="mb-3 flex items-center justify-between gap-2">
        <span className="flex flex-wrap items-center gap-1.5 text-xs text-neutral-500 dark:text-neutral-400">
          <span>
            {article.source} · {new Date(article.publishedAt).toLocaleString()}
          </span>
          {article.provider === "seed" && (
            <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-medium text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
              Demo
            </span>
          )}
        </span>
        <button
          type="button"
          onClick={() => ref.current?.close()}
          className="rounded-md px-2.5 py-1 text-sm text-neutral-500 hover:bg-neutral-100 hover:text-neutral-900 dark:hover:bg-neutral-800 dark:hover:text-neutral-100"
        >
          Close
        </button>
      </div>

      <h1 className="text-2xl leading-tight font-bold">{article.title}</h1>

      <div className="my-4 flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => toggleBookmark.mutate()}
          disabled={toggleBookmark.isPending}
          className="rounded-md border border-neutral-300 px-3 py-1 text-sm font-medium hover:bg-neutral-100 disabled:opacity-50 dark:border-neutral-700 dark:hover:bg-neutral-800"
        >
          {isBookmarked ? "Bookmarked ✓" : "Bookmark"}
        </button>
        <button
          type="button"
          onClick={() => addHistory.mutate()}
          disabled={addHistory.isPending}
          className="rounded-md border border-neutral-300 px-3 py-1 text-sm font-medium hover:bg-neutral-100 disabled:opacity-50 dark:border-neutral-700 dark:hover:bg-neutral-800"
        >
          {addHistory.isSuccess ? "In history ✓" : "Add to History"}
        </button>
        <button
          type="button"
          onClick={() =>
            ref.current
              ?.querySelector("#ask-panel")
              ?.scrollIntoView({ behavior: "smooth", block: "start" })
          }
          className="rounded-md border border-neutral-300 px-3 py-1 text-sm font-medium hover:bg-neutral-100 dark:border-neutral-700 dark:hover:bg-neutral-800"
        >
          Ask AI ↓
        </button>
        <a
          href={article.url}
          target="_blank"
          rel="noreferrer"
          className="ml-auto text-sm text-blue-600 underline-offset-2 hover:underline dark:text-blue-400"
        >
          Read on {article.source} ↗
        </a>
      </div>

      {authError && (
        <p className="mb-3 rounded-md bg-amber-50 px-3 py-2 text-sm text-amber-800 dark:bg-amber-950/40 dark:text-amber-200">
          Please{" "}
          <Link to="/login" onClick={() => ref.current?.close()} className="underline">
            sign in
          </Link>{" "}
          to save bookmarks or reading history.
        </p>
      )}
      {(toggleBookmark.isError || addHistory.isError) && !authError && (
        <p className="mb-3 text-sm text-red-600 dark:text-red-400">
          Couldn’t save right now. Please try again.
        </p>
      )}

      {full.isPending && (
        <p className="py-6 text-sm text-neutral-500">Loading article…</p>
      )}
      {full.isError && (
        <p className="py-6 text-sm text-red-600 dark:text-red-400">
          Couldn’t load the article.
        </p>
      )}

      {full.data && (
        <div className="space-y-3 leading-relaxed text-neutral-800 dark:text-neutral-200">
          {full.data.content
            .split("\n")
            .filter(Boolean)
            .map((paragraph, i) => (
              <p key={i}>{paragraph}</p>
            ))}
          {!full.data.complete && (
            <p className="rounded-md bg-neutral-100 p-3 text-sm text-neutral-600 dark:bg-neutral-800 dark:text-neutral-400">
              Only a preview is available here. Open the original link above for
              the full story.
            </p>
          )}
        </div>
      )}

      <AskPanel articleId={article.id} />
      </div>
    </dialog>
  );
}
