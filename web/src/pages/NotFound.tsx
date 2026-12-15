import { Link } from "react-router-dom";

export function NotFound() {
  return (
    <main className="mx-auto max-w-md px-4 py-16 text-center">
      <h1 className="text-3xl font-bold">404</h1>
      <p className="mt-2 text-sm text-neutral-600 dark:text-neutral-400">
        We couldn’t find that page.
      </p>
      <Link
        to="/"
        className="mt-5 inline-block rounded-md bg-neutral-900 px-4 py-2 text-sm font-medium text-white hover:bg-neutral-700 dark:bg-neutral-100 dark:text-neutral-900 dark:hover:bg-neutral-300"
      >
        Back to feed
      </Link>
    </main>
  );
}
