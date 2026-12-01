import { Link } from "react-router-dom";

import { EmptyState } from "@/components/ui";

export function NotFoundPage() {
  return (
    <EmptyState
      title="صفحه پیدا نشد"
      description="آدرس واردشده وجود ندارد یا به آن دسترسی ندارید."
      action={<Link to="/" className="text-sm text-brand-600 hover:underline">بازگشت به داشبورد</Link>}
    />
  );
}
