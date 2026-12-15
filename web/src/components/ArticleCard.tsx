import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { api, Article } from "../api";

export function ArticleCard({
  article,
  onOpen,
}: {
  article: Article;
  onOpen: (a: Article) => void;
}) {
  const [showSummary, setShowSummary] = useState(false);
  const [imgFailed, setImgFailed] = useState(false);

  const summary = useMutation({
    mutationFn: () =>
      api<{ bullets: string[] }>(`/articles/${article.id}/summary`, "POST"),
  });

  function toggleSummary() {
    if (!showSummary && !summary.data && !summary.isPending) {
      summary.mutate();
    }
    setShowSummary((prev) => !prev);
  }

  return (
    <article className="flex h-full flex-col rounded-xl border border-neutral-200 bg-white p-4 shadow-xs transition-shadow hover:shadow-sm dark:border-neutral-800 dark:bg-neutral-900">
      <button
        type="button"
        className="block w-full text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-neutral-400"
        onClick={() => onOpen(article)}
      >
        {article.imageUrl && !imgFailed && (
          <img
            src={article.imageUrl}
            alt=""
            loading="lazy"
            onError={() => setImgFailed(true)}
            className="mb-3 aspect-video w-full rounded-lg bg-neutral-200 object-cover dark:bg-neutral-800"
          />
        )}
        <h2 className="text-lg leading-snug font-semibold text-neutral-900 dark:text-neutral-100">
          {article.title}
        </h2>
        <p className="mt-1 flex flex-wrap items-center gap-1.5 text-xs text-neutral-500 dark:text-neutral-400">
          <span>
            {article.source} · {new Date(article.publishedAt).toLocaleString()}
          </span>
          {article.provider === "seed" && (
            <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-medium text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
              Demo
            </span>
          )}
        </p>
      </button>

      <div aria-live="polite" className="my-3 flex-1 text-sm leading-relaxed text-neutral-700 dark:text-neutral-300">
        {!showSummary && article.description && <p>{article.description}</p>}
        {showSummary && summary.isPending && (
          <p className="text-neutral-500 dark:text-neutral-400">Summarizing…</p>
        )}
        {showSummary && summary.isError && (
          <p className="text-red-600 dark:text-red-400">
            Summary failed. Toggle to try again.
          </p>
        )}
        {showSummary && summary.data && (
          <div className="rounded-lg bg-neutral-100 p-3 dark:bg-neutral-800/70">
            <p className="mb-1.5 text-xs font-medium tracking-wide text-neutral-500 uppercase dark:text-neutral-400">
              Auto summary
            </p>
            <ul className="list-disc space-y-1 pl-5">
              {summary.data.bullets.map((bullet, idx) => (
                <li key={idx}>{bullet}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div className="mt-auto flex items-center justify-between gap-2 pt-1">
        <button
          type="button"
          onClick={toggleSummary}
          disabled={summary.isPending && showSummary}
          className="rounded-md border border-neutral-300 px-3 py-1 text-xs font-medium text-neutral-700 hover:bg-neutral-100 disabled:opacity-50 dark:border-neutral-700 dark:text-neutral-300 dark:hover:bg-neutral-800"
        >
          {showSummary ? "Hide summary" : "Summarize"}
        </button>

        <div className="flex gap-1.5">
          {article.categories.map((cat) => (
            <span
              key={cat}
              className="rounded bg-neutral-100 px-2 py-0.5 text-[11px] text-neutral-500 capitalize dark:bg-neutral-800 dark:text-neutral-400"
            >
              {cat}
            </span>
          ))}
        </div>
      </div>
    </article>
  );
}
