import { Link, NavLink } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

function navClass({ isActive }: { isActive: boolean }) {
  return `rounded-md px-2.5 py-1.5 text-sm transition-colors ${
    isActive
      ? "bg-neutral-900 font-medium text-white dark:bg-neutral-100 dark:text-neutral-900"
      : "text-neutral-600 hover:bg-neutral-100 hover:text-neutral-900 dark:text-neutral-400 dark:hover:bg-neutral-800 dark:hover:text-neutral-100"
  }`;
}

export function Navbar() {
  const { user, logout } = useAuth();

  return (
    <header className="border-b border-neutral-200 bg-white dark:border-neutral-800 dark:bg-neutral-900">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3 sm:px-6">
        <Link
          to="/"
          className="text-base font-bold tracking-tight text-neutral-900 dark:text-neutral-100"
        >
          News
        </Link>

        <nav className="flex items-center gap-1" aria-label="Primary">
          <NavLink to="/" end className={navClass}>
            Feed
          </NavLink>
          <NavLink to="/briefing" className={navClass}>
            Catch me up
          </NavLink>
          <NavLink to="/library" className={navClass}>
            Library
          </NavLink>

          {user ? (
            <button
              onClick={() => logout.mutate()}
              disabled={logout.isPending}
              title={user.email}
              className="ml-1 rounded-md border border-neutral-300 px-2.5 py-1.5 text-sm text-neutral-700 hover:bg-neutral-100 disabled:opacity-50 dark:border-neutral-700 dark:text-neutral-300 dark:hover:bg-neutral-800"
            >
              Sign out
            </button>
          ) : (
            <NavLink to="/login" className={navClass}>
              Sign in
            </NavLink>
          )}
        </nav>
      </div>
    </header>
  );
}
