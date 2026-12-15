import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Article, Category, isCategory } from "../api";
import { CategoryTabs } from "../components/CategoryTabs";
import { Feed } from "../components/Feed";
import { ReaderModal } from "../components/ReaderModal";

export function Home() {
  const [params, setParams] = useSearchParams();
  const rawCategory = params.get("category");
  const category: Category = isCategory(rawCategory) ? rawCategory : "all";
  const [openArticle, setOpenArticle] = useState<Article | null>(null);

  return (
    <>
      <CategoryTabs
        active={category}
        onChange={(c) => setParams(c === "all" ? {} : { category: c })}
      />
      <Feed category={category} onOpen={setOpenArticle} />
      {openArticle && (
        <ReaderModal
          key={openArticle.id}
          article={openArticle}
          onClose={() => setOpenArticle(null)}
        />
      )}
    </>
  );
}
