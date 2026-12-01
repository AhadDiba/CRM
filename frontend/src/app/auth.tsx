import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createContext, useContext, type ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";

import { Spinner } from "@/components/ui";
import { api, ApiError } from "@/lib/api";
import type { Me } from "@/lib/types";

interface AuthValue {
  me: Me | null;
  loading: boolean;
  can: (code: string, departmentId?: number) => boolean;
  login: (username: string, password: string) => Promise<Me>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthValue | null>(null);
export const ME_KEY = ["auth", "me"];

async function fetchMe(): Promise<Me | null> {
  try {
    return await api.get<Me>("auth/me");
  } catch (err) {
    if (err instanceof ApiError && (err.status === 401 || err.status === 403)) return null;
    throw err;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({ queryKey: ME_KEY, queryFn: fetchMe, staleTime: 60_000, retry: 1 });

  const loginMutation = useMutation({
    mutationFn: (v: { username: string; password: string }) => api.post<Me>("auth/login", v),
    onSuccess: (me) => {
      qc.clear();
      qc.setQueryData(ME_KEY, me);
    },
  });

  const value: AuthValue = {
    me: data ?? null,
    loading: isLoading,
    // فقط برای نمایش؛ بررسی واقعی همیشه در Backend است
    can: (code, departmentId) => {
      const scope = data?.permissions[code];
      if (!scope) return false;
      if (scope === "all") return true;
      return departmentId !== undefined ? scope.includes(departmentId) : scope.length > 0;
    },
    login: (username, password) => loginMutation.mutateAsync({ username, password }),
    logout: async () => {
      await api.post("auth/logout").catch(() => undefined);
      qc.clear();
      qc.setQueryData(ME_KEY, null);
    },
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth باید داخل AuthProvider استفاده شود");
  return ctx;
}

export function FullPageSpinner() {
  return (
    <div className="flex h-dvh items-center justify-center text-brand-600">
      <Spinner className="size-8" />
    </div>
  );
}

export function RequireAuth({ children }: { children: ReactNode }) {
  const { me, loading } = useAuth();
  const location = useLocation();
  if (loading) return <FullPageSpinner />;
  if (!me) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return <>{children}</>;
}

export function RequirePermission({ code, children }: { code: string; children: ReactNode }) {
  const { can } = useAuth();
  if (!can(code)) return <Navigate to="/" replace />;
  return <>{children}</>;
}
