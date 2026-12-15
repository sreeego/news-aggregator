import { useMutation } from "@tanstack/react-query";
import { FormEvent, useState } from "react";
import { api } from "../api";

interface ChatMessage {
  role: "user" | "assistant";
  text: string;
  found?: boolean;
}

export function AskPanel({ articleId }: { articleId: string }) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const ask = useMutation({
    mutationFn: (q: string) =>
      api<{ found: boolean; answer: string }>(`/articles/${articleId}/ask`, "POST", {
        question: q,
      }),
    onSuccess: (data) => {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: data.answer, found: data.found },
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
    setMessages((prev) => [...prev, { role: "user", text: trimmed }]);
    setQuestion("");
    ask.mutate(trimmed);
  }

  return (
    <section className="mt-6 border-t border-neutral-200 pt-4 dark:border-neutral-800">
      <h3 className="mb-2 text-sm font-semibold text-neutral-900 dark:text-neutral-100">
        Ask the Article
      </h3>

      {messages.length > 0 && (
        <div className="mb-3 max-h-60 space-y-2 overflow-y-auto pr-1">
          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`rounded-lg px-3 py-2 text-sm ${
                msg.role === "user"
                  ? "ml-8 bg-neutral-900 text-white dark:bg-neutral-100 dark:text-neutral-900"
                  : msg.found === false
                    ? "mr-8 bg-amber-50 text-amber-900 dark:bg-amber-950/40 dark:text-amber-200"
                    : "mr-8 bg-neutral-100 text-neutral-800 dark:bg-neutral-800 dark:text-neutral-200"
              }`}
            >
              {msg.text}
            </div>
          ))}
          {ask.isPending && (
            <p className="text-xs text-neutral-400">Checking article…</p>
          )}
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask about this article…"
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
