import { Badge } from "@/components/ui";
import { formatDateTime } from "@/lib/date";
import type { Announcement } from "@/lib/types";

export function AnnouncementCard({ item }: { item: Announcement }) {
  return (
    <article className="rounded-lg border border-zinc-200 p-4 dark:border-zinc-800">
      <div className="mb-2 flex items-start justify-between gap-3">
        <h3 className="font-semibold leading-7">{item.title}</h3>
        {item.is_pinned && <Badge tone="brand">سنجاق‌شده</Badge>}
      </div>
      <p className="whitespace-pre-line text-sm leading-7 text-zinc-700 dark:text-zinc-300">{item.body}</p>
      <p className="mt-3 text-xs text-zinc-500">
        {item.author_name} · {formatDateTime(item.publish_at)}
      </p>
    </article>
  );
}
