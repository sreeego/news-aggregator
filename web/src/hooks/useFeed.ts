import { useInfiniteQuery } from "@tanstack/react-query";
import { api, Category, FeedPage } from "../api";

export function useFeed(category: Category) {
  return useInfiniteQuery({
    queryKey: ["feed", category],
    initialPageParam: null as string | null,
    queryFn: ({ pageParam }) =>
      api<FeedPage>(
        `/articles?category=${category}` +
          (pageParam ? `&cursor=${encodeURIComponent(pageParam)}` : ""),
      ),
    getNextPageParam: (last) => last.nextCursor,
  });
}
