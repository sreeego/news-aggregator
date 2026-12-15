import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, ApiError, User } from "../api";

export function useAuth() {
  const queryClient = useQueryClient();

  const query = useQuery<User | null>({
    queryKey: ["me"],
    queryFn: async () => {
      try {
        return await api<User>("/auth/me");
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) return null;
        throw err;
      }
    },
    retry: false,
    staleTime: 60_000,
  });

  const logout = useMutation({
    mutationFn: () => api<void>("/auth/logout", "POST"),
    onSuccess: () => {
      queryClient.setQueryData(["me"], null);
      queryClient.removeQueries({ queryKey: ["bookmarks"] });
      queryClient.removeQueries({ queryKey: ["history"] });
      queryClient.removeQueries({ queryKey: ["briefing"] });
    },
  });

  return {
    user: query.data ?? null,
    isLoading: query.isPending,
    logout,
  };
}
