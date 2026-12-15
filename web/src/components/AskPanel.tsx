import { useMutation } from "@tanstack/react-query";
import { FormEvent, useEffect, useState } from "react";
import { api } from "../api";

interface ChatMessage {
  role: "user" | "assistant";
  text: string;
  found?: boolean;
  mode?: "gemini" | "extractive";
}

function storageKey(articleId: string) {
  return `ask-chat:${articleId}`;
}

function loadMessages(articleId: string): ChatMessage[] {
  try {
    const raw = localStorage.getItem(storageKey(articleId));
    return raw ? (JSON.parse(raw) as ChatMessage[]) : [];
  } catch {
    return [];
  }
}

export function AskPanel({ articleId }: { articleId: string }) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>(() =>
    loadMessages(articleId),
  );

  useEffect(() => {
    try {
      if (messages.length > 0) {
        localStorage.setItem(storageKey(articleId), JSON.stringify(messages));
      } else {
        localStorage.removeItem(storageKey(articleId));
      }
    } catch {
      // ignore storage quota errors
    }
  }, [articleId, messages]);

  const ask = useMutation({
    mutationFn: ({ q, history }: { q: string; history: ChatMessage[] }) =>
      api<{ found: boolean; answer: string; mode?: "gemini" | "extractive" }>(
        `/articles/${articleId}/ask`,
        "POST",
        {
          question: q,
          history: history.slice(-10).map((m) => ({
            role: m.role,
            text: m.text,
          })),
        },
      ),
    onSuccess: (data) => {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer,
          found: data.found,
          mode: data.mode,
        },
      ]);
    },
    onError: () => {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Couldn’t answer right now. Please try again.",
          found: false,
        },
      ]);
    },
  });

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const trimmed = question.trim();
    if (trimmed.length < 3 || ask.isPending) return;
    const priorHistory = messages;
    setMessages((prev) => [...prev, { role: "user", text: trimmed }]);
    setQuestion("");
    ask.mutate({ q: trimmed, history: priorHistory });
  }

  return (
    <section
      id="ask-panel"
      className="mt-6 border-t border-neutral-200 pt-4 dark:border-neutral-800"
    >
      <div className="mb-2 flex items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-semibold text-neutral-900 dark:text-neutral-100">
            Ask the Article
          </h3>
          <p className="text-xs text-neutral-500 dark:text-neutral-400">
            Multi-turn chat powered by Gemini (with local fallback). Saved for
            this article.
          </p>
        </div>

        {messages.length > 0 && (
          <button
            type="button"
            onClick={() => setMessages([])}
            className="rounded-md border border-neutral-300 px-2.5 py-1 text-xs text-neutral-600 hover:bg-neutral-100 dark:border-neutral-700 dark:text-neutral-400 dark:hover:bg-neutral-800"
          >
            Clear chat
          </button>
        )}
      </div>

      {messages.length > 0 && (
        <div className="mb-3 max-h-60 space-y-2 overflow-y-auto rounded-lg border border-neutral-100 bg-neutral-50/70 p-3 dark:border-neutral-800 dark:bg-neutral-950/40">
          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`rounded-lg px-3 py-2 text-sm ${
                msg.role === "user"
                  ? "ml-8 bg-neutral-900 text-white dark:bg-neutral-100 dark:text-neutral-900"
                  : msg.found === false
                    ? "mr-8 bg-amber-50 text-amber-900 dark:bg-amber-950/40 dark:text-amber-200"
                    : "mr-8 bg-white text-neutral-800 shadow-xs dark:bg-neutral-800 dark:text-neutral-200"
              }`}
            >
              <p>{msg.text}</p>
              {msg.role === "assistant" && msg.mode && (
                <p className="mt-1 text-[10px] tracking-wide text-neutral-400 uppercase">
                  {msg.mode === "gemini" ? "Gemini" : "Extractive fallback"}
                </p>
              )}
            </div>
          ))}
          {ask.isPending && (
            <p className="text-xs text-neutral-400">Thinking…</p>
          )}
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a follow-up question about this article…"
          aria-label="Question"
          className="flex-1 rounded-md border border-neutral-300 bg-transparent px-3 py-1.5 text-sm focus:border-neutral-500 focus:outline-none dark:border-neutral-700"
        />
        <button
          type="submit"
          disabled={question.trim().length < 3 || ask.isPending}
          className="rounded-md bg-neutral-900 px-3.5 py-1.5 text-sm font-medium text-white hover:bg-neutral-700 disabled:opacity-40 dark:bg-neutral-100 dark:text-neutral-900 dark:hover:bg-neutral-300"
        >
          Ask
        </button>
      </form>
    </section>
  );
}
