import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { useAuth } from "@/app/auth";
import { Card, EmptyState, ErrorState, PageHeader, Skeleton } from "@/components/ui";
import { AnnouncementCard } from "@/features/announcements/AnnouncementCard";
import { api, errorMessage } from "@/lib/api";
import { formatRelative } from "@/lib/date";
import { formatNumber } from "@/lib/digits";
import { TaskRow } from "@/features/tasks/shared";
import type { Dashboard, TaskSummary } from "@/lib/types";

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
          {data.tasks && <TaskSection tasks={data.tasks} />}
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

function TaskSection({ tasks }: { tasks: TaskSummary }) {
  const open = tasks.by_status.new + tasks.by_status.in_progress + tasks.by_status.returned;
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="تسک‌های باز" value={open} to="/tasks?open=true" />
        <Stat label="منتظر تأیید" value={tasks.by_status.done_by_user} to="/tasks?status=done_by_user" />
        <Stat label="عقب‌افتاده" value={tasks.overdue} to="/tasks?overdue=true" danger={tasks.overdue > 0} />
        <Stat label="تأییدشده" value={tasks.by_status.approved} to="/tasks?status=approved" />
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-5">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-semibold">کارهای من</h2>
            <Link to="/tasks?assignee=me&open=true" className="text-sm text-brand-600 hover:underline">
              همه ({formatNumber(tasks.mine_count)})
            </Link>
          </div>
          {tasks.mine.length === 0 ? (
            <EmptyState title="کار بازی برای شما وجود ندارد" />
          ) : (
            <div className="-mx-3">{tasks.mine.map((t) => <TaskRow key={t.id} task={t} />)}</div>
          )}
        </Card>
        {tasks.awaiting_approval && (
          <Card className="p-5">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="font-semibold">منتظر تأیید شما</h2>
              <Link to="/tasks?status=done_by_user" className="text-sm text-brand-600 hover:underline">همه</Link>
            </div>
            {tasks.awaiting_approval.length === 0 ? (
              <EmptyState title="تسکی منتظر تأیید نیست" />
            ) : (
              <div className="-mx-3">{tasks.awaiting_approval.map((t) => <TaskRow key={t.id} task={t} />)}</div>
            )}
          </Card>
        )}
      </div>
    </div>
  );
}

function Stat({ label, value, sub, to, danger }: { label: string; value: number; sub?: string; to?: string; danger?: boolean }) {
  const content = (
    <Card className="h-full p-4 transition-colors hover:border-brand-500/50">
      <p className="text-sm text-zinc-500">{label}</p>
      <p className={danger ? "mt-2 text-2xl font-bold text-red-600 dark:text-red-400" : "mt-2 text-2xl font-bold"}>{formatNumber(value)}</p>
      {sub && <p className="mt-1 text-xs text-zinc-400">{sub}</p>}
    </Card>
  );
  return to ? <Link to={to}>{content}</Link> : content;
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
