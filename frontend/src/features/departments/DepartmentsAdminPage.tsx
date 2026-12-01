import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import {
  Badge, Button, Card, Checkbox, ErrorState, Field, Input, Modal, PageHeader, Skeleton, Textarea,
} from "@/components/ui";
import { useToast } from "@/components/ui/toast";
import { api, ApiError, errorMessage, type FieldErrors, type Paginated } from "@/lib/api";
import { formatNumber, toEnDigits } from "@/lib/digits";
import type { Department, Member, UserRow } from "@/lib/types";

export function DepartmentsAdminPage() {
  const [editing, setEditing] = useState<Department | "new" | null>(null);
  const [membersOf, setMembersOf] = useState<Department | null>(null);
  const list = useQuery({ queryKey: ["departments"], queryFn: () => api.get<Department[]>("departments") });

  return (
    <div>
      <PageHeader title="دپارتمان‌ها" actions={<Button onClick={() => setEditing("new")}>دپارتمان جدید</Button>} />
      {list.isLoading && <Skeleton className="h-40" />}
      {list.error && <ErrorState message={errorMessage(list.error)} onRetry={() => list.refetch()} />}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {list.data?.map((d) => (
          <Card key={d.id} className="flex flex-col p-5">
            <div className="flex items-start justify-between">
              <Link to={`/departments/${d.id}`} className="font-semibold hover:text-brand-600">{d.name}</Link>
              {!d.is_active && <Badge tone="red">غیرفعال</Badge>}
            </div>
            <p className="mt-1 ltr text-xs text-zinc-400">{d.code}</p>
            <p className="mt-3 flex-1 text-sm text-zinc-600 dark:text-zinc-400">{d.description || "بدون توضیحات"}</p>
            <p className="mt-3 text-sm text-zinc-500">{formatNumber(d.member_count)} عضو فعال</p>
            <div className="mt-4 flex gap-2">
              <Button size="sm" variant="secondary" onClick={() => setEditing(d)}>ویرایش</Button>
              <Button size="sm" variant="secondary" onClick={() => setMembersOf(d)}>مدیریت اعضا</Button>
            </div>
          </Card>
        ))}
      </div>
      {editing && <DepartmentForm department={editing === "new" ? null : editing} onClose={() => setEditing(null)} />}
      {membersOf && <MembersModal department={membersOf} onClose={() => setMembersOf(null)} />}
    </div>
  );
}

function DepartmentForm({ department, onClose }: { department: Department | null; onClose: () => void }) {
  const toast = useToast();
  const qc = useQueryClient();
  const [form, setForm] = useState({
    code: department?.code ?? "",
    name: department?.name ?? "",
    description: department?.description ?? "",
    sort_order: String(department?.sort_order ?? 0),
    is_active: department?.is_active ?? true,
  });
  const [errors, setErrors] = useState<FieldErrors>({});

  const save = useMutation({
    mutationFn: () => {
      const body = { ...form, sort_order: Number(toEnDigits(form.sort_order)) || 0 };
      return department ? api.patch(`departments/${department.id}`, body) : api.post("departments", body);
    },
    onSuccess: () => {
      toast.success("دپارتمان ذخیره شد.");
      qc.invalidateQueries({ queryKey: ["departments"] });
      qc.invalidateQueries({ queryKey: ["auth", "me"] });
      onClose();
    },
    onError: (err) => {
      if (err instanceof ApiError) setErrors(err.fields);
      toast.error(errorMessage(err));
    },
  });

  function submit(e: FormEvent) {
    e.preventDefault();
    const local: FieldErrors = {};
    if (!form.name.trim()) local.name = ["نام الزامی است."];
    if (!/^[a-z0-9-_]+$/.test(form.code)) local.code = ["کد فقط حروف کوچک انگلیسی، عدد و خط تیره باشد."];
    setErrors(local);
    if (!Object.keys(local).length) save.mutate();
  }

  return (
    <Modal
      open
      title={department ? `ویرایش ${department.name}` : "دپارتمان جدید"}
      onClose={onClose}
      footer={<><Button type="submit" form="dept-form" loading={save.isPending}>ذخیره</Button><Button variant="ghost" onClick={onClose}>انصراف</Button></>}
    >
      <form id="dept-form" onSubmit={submit} className="space-y-4" noValidate>
        <Field label="نام" error={errors.name}>
          {(id) => <Input id={id} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />}
        </Field>
        <Field label="کد" error={errors.code} hint="شناسه انگلیسی ثابت، مثلاً support">
          {(id) => <Input id={id} dir="ltr" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toLowerCase() })} />}
        </Field>
        <Field label="توضیحات" error={errors.description}>
          {(id) => <Textarea id={id} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />}
        </Field>
        <Field label="ترتیب نمایش" error={errors.sort_order}>
          {(id) => <Input id={id} inputMode="numeric" className="w-28" value={form.sort_order} onChange={(e) => setForm({ ...form, sort_order: e.target.value })} />}
        </Field>
        {department && <Checkbox label="دپارتمان فعال است" checked={form.is_active} onChange={(v) => setForm({ ...form, is_active: v })} />}
      </form>
    </Modal>
  );
}

function MembersModal({ department, onClose }: { department: Department; onClose: () => void }) {
  const toast = useToast();
  const qc = useQueryClient();
  const [selected, setSelected] = useState<number[] | null>(null);
  const [filter, setFilter] = useState("");

  const users = useQuery({
    queryKey: ["users", "all-active"],
    queryFn: () => api.get<Paginated<UserRow>>("users", { is_active: "true", page_size: 100 }),
  });
  const members = useQuery({
    queryKey: ["department", String(department.id), "members"],
    queryFn: () => api.get<Member[]>(`departments/${department.id}/members`),
  });
  const current = selected ?? members.data?.map((m) => m.id) ?? [];

  const save = useMutation({
    mutationFn: () => api.put(`departments/${department.id}/members`, { user_ids: current }),
    onSuccess: () => {
      toast.success("اعضای دپارتمان به‌روز شد.");
      qc.invalidateQueries({ queryKey: ["departments"] });
      qc.invalidateQueries({ queryKey: ["department"] });
      qc.invalidateQueries({ queryKey: ["users"] });
      onClose();
    },
    onError: (err) => toast.error(errorMessage(err)),
  });

  const visible = users.data?.results.filter((u) => u.full_name.includes(filter) || u.username.includes(filter)) ?? [];

  return (
    <Modal
      open
      size="lg"
      title={`اعضای ${department.name}`}
      onClose={onClose}
      footer={<><Button loading={save.isPending} disabled={!members.data} onClick={() => save.mutate()}>ذخیره اعضا</Button><Button variant="ghost" onClick={onClose}>انصراف</Button></>}
    >
      <Input placeholder="جستجوی کاربر…" value={filter} onChange={(e) => setFilter(e.target.value)} className="mb-4" />
      {(users.isLoading || members.isLoading) && <Skeleton className="h-32" />}
      {users.data && users.data.count > users.data.results.length && (
        <p className="mb-3 text-xs text-amber-600">فقط ۱۰۰ کاربر اول نمایش داده می‌شود؛ برای بقیه از صفحه کاربران استفاده کنید.</p>
      )}
      <div className="grid gap-2 sm:grid-cols-2">
        {members.data && visible.map((u) => (
          <Checkbox
            key={u.id}
            label={`${u.full_name} (${u.username})`}
            checked={current.includes(u.id)}
            onChange={(on) => setSelected(on ? [...current, u.id] : current.filter((x) => x !== u.id))}
          />
        ))}
      </div>
    </Modal>
  );
}
