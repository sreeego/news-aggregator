import { useMutation, useQueryClient } from "@tanstack/react-query";
import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, ApiError, User } from "../api";

export function Login() {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const submit = useMutation({
    mutationFn: () =>
      api<User>(`/auth/${mode}`, "POST", { email: email.trim(), password }),
    onSuccess: (user) => {
      queryClient.setQueryData(["me"], user);
      navigate("/");
    },
  });

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    submit.mutate();
  }

  return (
    <main className="mx-auto max-w-sm p-6">
      <div className="rounded-2xl border border-neutral-200 bg-white p-6 shadow-xs dark:border-neutral-800 dark:bg-neutral-900">
        <h1 className="mb-1 text-xl font-bold">
          {mode === "login" ? "Sign in" : "Create account"}
        </h1>
        <p className="mb-5 text-sm text-neutral-500 dark:text-neutral-400">
          {mode === "login"
            ? "Access your bookmarks, history, and daily briefing."
            : "Save bookmarks and personalize your daily briefing."}
        </p>

        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label
              htmlFor="email"
              className="mb-1 block text-xs font-medium text-neutral-700 dark:text-neutral-300"
            >
              Email
            </label>
            <input
              id="email"
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-md border border-neutral-300 bg-transparent px-3 py-2 text-sm focus:border-neutral-500 focus:outline-none dark:border-neutral-700"
            />
          </div>

          <div>
            <label
              htmlFor="password"
              className="mb-1 block text-xs font-medium text-neutral-700 dark:text-neutral-300"
            >
              Password {mode === "register" && "(min 8 characters)"}
            </label>
            <input
              id="password"
              type="password"
              required
              minLength={8}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-md border border-neutral-300 bg-transparent px-3 py-2 text-sm focus:border-neutral-500 focus:outline-none dark:border-neutral-700"
            />
          </div>

          {submit.isError && (
            <p className="text-sm text-red-600 dark:text-red-400">
              {submit.error instanceof ApiError
                ? submit.error.message
                : "Something went wrong. Please try again."}
            </p>
          )}

          <button
            type="submit"
            disabled={submit.isPending}
            className="w-full rounded-md bg-neutral-900 px-4 py-2 text-sm font-medium text-white hover:bg-neutral-700 disabled:opacity-50 dark:bg-neutral-100 dark:text-neutral-900 dark:hover:bg-neutral-300"
          >
            {submit.isPending
              ? "Please wait…"
              : mode === "login"
                ? "Sign in"
                : "Create account"}
          </button>
        </form>

        <p className="mt-4 text-center text-xs text-neutral-500">
          {mode === "login" ? "New here?" : "Already have an account?"}{" "}
          <button
            type="button"
            onClick={() => {
              setMode(mode === "login" ? "register" : "login");
              submit.reset();
            }}
            className="font-medium text-neutral-900 underline dark:text-neutral-100"
          >
            {mode === "login" ? "Create an account" : "Sign in"}
          </button>
        </p>
      </div>
    </main>
  );
}
