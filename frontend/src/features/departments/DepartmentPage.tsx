import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";

import { Card, EmptyState, ErrorState, PageHeader, Skeleton } from "@/components/ui";
import { api, errorMessage, type Paginated } from "@/lib/api";
import { formatRelative } from "@/lib/date";
import { formatNumber } from "@/lib/digits";
import { TaskCard } from "@/features/tasks/shared";
import type { ActivityEntry, Department, Member, Task } from "@/lib/types";

/** صفحه دپارتمان: تسک‌های باز، اعضا و فعالیت اخیر. */
export function DepartmentPage() {
  const { id } = useParams();
  const dept = useQuery({ queryKey: ["department", id], queryFn: () => api.get<Department>(`departments/${id}`) });
  const members = useQuery({ queryKey: ["department", id, "members"], queryFn: () => api.get<Member[]>(`departments/${id}/members`), enabled: dept.isSuccess });
  const tasks = useQuery({
    queryKey: ["tasks", "department", id],
    queryFn: () => api.get<Paginated<Task>>("tasks", { department: id, open: "true", ordering: "due_at", page_size: 6 }),
    enabled: dept.isSuccess,
  });
  const activity = useQuery({ queryKey: ["department", id, "activity"], queryFn: () => api.get<ActivityEntry[]>(`departments/${id}/activity`), enabled: dept.isSuccess });

  if (dept.isLoading) return <Skeleton className="h-40" />;
  if (dept.error) return <ErrorState message={errorMessage(dept.error)} />;
  if (!dept.data) return null;

  return (
    <div>
      <PageHeader title={dept.data.name} description={dept.data.description || `${formatNumber(dept.data.member_count)} عضو فعال`} />
      <Card className="mb-6 p-5">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="font-semibold">تسک‌های باز {tasks.data ? `(${formatNumber(tasks.data.count)})` : ""}</h2>
          <Link to={`/tasks?department=${id}`} className="text-sm text-brand-600 hover:underline">همه تسک‌های دپارتمان</Link>
        </div>
        {tasks.isLoading && <Skeleton className="h-40" />}
        {tasks.data?.results.length === 0 && <EmptyState title="تسک بازی در این دپارتمان نیست" />}
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {tasks.data?.results.map((t) => <TaskCard key={t.id} task={t} />)}
        </div>
      </Card>
      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-5">
          <h2 className="mb-4 font-semibold">اعضا</h2>
          {members.isLoading && <Skeleton className="h-24" />}
          {members.data?.length === 0 && <EmptyState title="هنوز عضوی ندارد" />}
          <ul className="divide-y divide-zinc-100 dark:divide-zinc-800">
            {members.data?.map((m) => (
              <li key={m.id} className="flex items-center gap-3 py-2.5">
                <span className="flex size-8 items-center justify-center rounded-full bg-zinc-100 text-sm font-semibold dark:bg-zinc-800">
                  {m.full_name.charAt(0)}
                </span>
                <div>
                  <p className="text-sm font-medium">{m.full_name}</p>
                  <p className="ltr text-xs text-zinc-500">{m.username}</p>
                </div>
              </li>
            ))}
          </ul>
        </Card>
        <Card className="p-5">
          <h2 className="mb-4 font-semibold">فعالیت‌های اخیر</h2>
          {activity.isLoading && <Skeleton className="h-24" />}
          {activity.data?.length === 0 && <EmptyState title="فعالیتی ثبت نشده است" />}
          <ul className="space-y-3">
            {activity.data?.map((a) => (
              <li key={a.id} className="text-sm">
                <span className="font-medium">{a.actor_name || "سیستم"}</span>{" "}
                <span className="text-zinc-600 dark:text-zinc-400">{a.action_label}</span>
                <p className="text-xs text-zinc-400">{formatRelative(a.created_at)}</p>
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </div>
  );
}
