import { Category } from "../api";

const TABS: [Category, string][] = [
  ["all", "All"],
  ["tech", "Tech"],
  ["finance", "Finance"],
  ["global", "Global"],
  ["sports", "Sports"],
];

export function CategoryTabs({
  active,
  onChange,
}: {
  active: Category;
  onChange: (c: Category) => void;
}) {
  return (
    <nav
      aria-label="Categories"
      className="sticky top-0 z-10 border-b border-neutral-200 bg-white/95 backdrop-blur dark:border-neutral-800 dark:bg-neutral-900/95"
    >
      <div className="mx-auto flex max-w-6xl gap-2 overflow-x-auto px-4 py-2.5 sm:px-6">
        {TABS.map(([id, label]) => {
          const isActive = active === id;
          return (
            <button
              key={id}
              onClick={() => onChange(id)}
              aria-pressed={isActive}
              className={`shrink-0 rounded-full px-3.5 py-1 text-sm transition-colors ${
                isActive
                  ? "bg-neutral-900 font-medium text-white dark:bg-neutral-100 dark:text-neutral-900"
                  : "text-neutral-600 hover:bg-neutral-100 dark:text-neutral-400 dark:hover:bg-neutral-800"
              }`}
            >
              {label}
            </button>
          );
        })}
      </div>
    </nav>
  );
}
