import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { useAuth } from "@/app/auth";
import { Card, EmptyState, ErrorState, PageHeader, Skeleton } from "@/components/ui";
import { AnnouncementCard } from "@/features/announcements/AnnouncementCard";
import { api, errorMessage } from "@/lib/api";
import { formatRelative } from "@/lib/date";
import { formatNumber } from "@/lib/digits";
import type { Dashboard } from "@/lib/types";

export function DashboardPage() {
  const { me } = useAuth();
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["dashboard"],
    queryFn: () => api.get<Dashboard>("reports/dashboard"),
  });

  return (
    <div>
      <PageHeader title={`سلام، ${me?.first_name ?? ""}`} description="خلاصه وضعیت امروز" />
      {isLoading && <DashboardSkeleton />}
      {error && <ErrorState message={errorMessage(error)} onRetry={() => refetch()} />}
      {data && (
        <div className="space-y-6">
          {data.stats && (
            <div className="grid grid-cols-2 gap-4 lg:grid-cols-3">
              <Stat label="کاربران فعال" value={data.stats.users_active} sub={`از ${formatNumber(data.stats.users_total)} کاربر`} />
              <Stat label="دپارتمان‌ها" value={data.stats.departments_total} />
              <Stat label="اعلان‌های فعال" value={data.stats.announcements_active} />
            </div>
          )}
          <div className="grid gap-6 lg:grid-cols-3">
            <Card className="p-5 lg:col-span-2">
              <h2 className="mb-4 font-semibold">اعلانات</h2>
              {data.announcements.length === 0 ? (
                <EmptyState title="اعلان فعالی وجود ندارد" />
              ) : (
                <div className="space-y-3">
                  {data.announcements.map((a) => (
                    <AnnouncementCard key={a.id} item={a} />
                  ))}
                </div>
              )}
            </Card>
            <div className="space-y-6">
              <Card className="p-5">
                <h2 className="mb-4 font-semibold">{data.role === "admin" ? "دپارتمان‌ها" : "دپارتمان‌های من"}</h2>
                {data.departments.length === 0 ? (
                  <p className="text-sm text-zinc-500">عضو هیچ دپارتمانی نیستید.</p>
                ) : (
                  <ul className="space-y-1">
                    {data.departments.map((d) => (
                      <li key={d.id}>
                        <Link
                          to={`/departments/${d.id}`}
                          className="flex items-center justify-between rounded-lg px-3 py-2 text-sm hover:bg-zinc-100 dark:hover:bg-zinc-800"
                        >
                          <span>{d.name}</span>
                          <span className="text-xs text-zinc-500">{formatNumber(d.member_count)} عضو</span>
                        </Link>
                      </li>
                    ))}
                  </ul>
                )}
              </Card>
              {data.recent_activity && (
                <Card className="p-5">
                  <h2 className="mb-4 font-semibold">فعالیت‌های اخیر</h2>
                  <ul className="space-y-3">
                    {data.recent_activity.map((a) => (
                      <li key={a.id} className="text-sm">
                        <span className="font-medium">{a.actor_name || "سیستم"}</span>{" "}
                        <span className="text-zinc-600 dark:text-zinc-400">{a.action_label}</span>
                        <p className="text-xs text-zinc-400">{formatRelative(a.created_at)}</p>
                      </li>
                    ))}
                  </ul>
                </Card>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function Stat({ label, value, sub }: { label: string; value: number; sub?: string }) {
  return (
    <Card className="p-4">
      <p className="text-sm text-zinc-500">{label}</p>
      <p className="mt-2 text-2xl font-bold">{formatNumber(value)}</p>
      {sub && <p className="mt-1 text-xs text-zinc-400">{sub}</p>}
    </Card>
  );
}

function DashboardSkeleton() {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {[0, 1, 2, 3].map((i) => (
          <Skeleton key={i} className="h-24" />
        ))}
      </div>
      <Skeleton className="h-64" />
    </div>
  );
}
