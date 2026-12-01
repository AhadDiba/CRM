import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { Button, Checkbox, Field, Input, Modal, Select, Skeleton, Textarea } from "@/components/ui";
import { JalaliDateTimeInput } from "@/components/ui/JalaliDateTimeInput";
import { useToast } from "@/components/ui/toast";
import { api, ApiError, errorMessage, type FieldErrors } from "@/lib/api";
import type { AssignmentType, Department, Member, TaskDetail, TaskPriority } from "@/lib/types";

import { useTaskMeta } from "./shared";

interface Props {
  task: TaskDetail | null;
  defaultDepartmentId?: number;
  onClose: () => void;
}

interface FormState {
  title: string;
  description: string;
  department_id: number | "";
  assignment_type: AssignmentType;
  assignee_ids: number[];
  priority: TaskPriority;
  due_at: string | null;
}

export function TaskFormModal({ task, defaultDepartmentId, onClose }: Props) {
  const isNew = task === null;
  const toast = useToast();
  const qc = useQueryClient();
  const navigate = useNavigate();
  const meta = useTaskMeta();
  const [form, setForm] = useState<FormState>({
    title: task?.title ?? "",
    description: task?.description ?? "",
    department_id: task?.department.id ?? defaultDepartmentId ?? "",
    assignment_type: task?.assignment_type ?? "department",
    assignee_ids: task?.assignees.map((a) => a.id) ?? [],
    priority: task?.priority ?? "medium",
    due_at: task?.due_at ?? null,
  });
  const [errors, setErrors] = useState<FieldErrors>({});

  const departments = useQuery({ queryKey: ["departments"], queryFn: () => api.get<Department[]>("departments") });
  const members = useQuery({
    queryKey: ["department", String(form.department_id), "members"],
    queryFn: () => api.get<Member[]>(`departments/${form.department_id}/members`),
    enabled: form.department_id !== "",
  });

  const save = useMutation({
    mutationFn: () => {
      const body = { ...form, assignee_ids: form.assignment_type === "users" ? form.assignee_ids : [] };
      if (isNew) return api.post<TaskDetail>("tasks", body);
      // دپارتمان تسک پس از ایجاد تغییر نمی‌کند
      const { department_id: _ignored, ...rest } = body;
      void _ignored;
      return api.patch<TaskDetail>(`tasks/${task.id}`, rest);
    },
    onSuccess: (saved) => {
      toast.success(isNew ? "تسک ساخته شد." : "تغییرات تسک ذخیره شد.");
      qc.invalidateQueries({ queryKey: ["tasks"] });
      qc.invalidateQueries({ queryKey: ["task", String(saved.id)] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
      onClose();
      if (isNew) navigate(`/tasks/${saved.id}`);
    },
    onError: (err) => {
      if (err instanceof ApiError) setErrors(err.fields);
      toast.error(errorMessage(err));
    },
  });

  function submit(e: FormEvent) {
    e.preventDefault();
    const local: FieldErrors = {};
    if (!form.title.trim()) local.title = ["عنوان الزامی است."];
    if (form.department_id === "") local.department_id = ["دپارتمان را انتخاب کنید."];
    if (form.assignment_type === "users" && form.assignee_ids.length === 0) local.assignee_ids = ["دست‌کم یک مسئول انتخاب کنید."];
    setErrors(local);
    if (Object.keys(local).length === 0) save.mutate();
  }

  const activeDepartments = departments.data?.filter((d) => d.is_active) ?? [];

  return (
    <Modal
      open
      size="lg"
      title={isNew ? "تسک جدید" : "ویرایش تسک"}
      onClose={onClose}
      footer={
        <>
          <Button type="submit" form="task-form" loading={save.isPending}>ذخیره</Button>
          <Button variant="ghost" onClick={onClose}>انصراف</Button>
        </>
      }
    >
      <form id="task-form" onSubmit={submit} className="space-y-4" noValidate>
        <Field label="عنوان" error={errors.title}>
          {(id) => <Input id={id} maxLength={200} value={form.title} invalid={!!errors.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />}
        </Field>
        <Field label="توضیحات" error={errors.description}>
          {(id) => <Textarea id={id} rows={4} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />}
        </Field>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="دپارتمان" error={errors.department_id} hint={isNew ? undefined : "دپارتمان پس از ایجاد قابل تغییر نیست."}>
            {(id) => (
              <Select
                id={id}
                className="w-full"
                disabled={!isNew}
                value={form.department_id}
                onChange={(e) => setForm({ ...form, department_id: e.target.value ? Number(e.target.value) : "", assignee_ids: [] })}
              >
                <option value="">انتخاب کنید…</option>
                {activeDepartments.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
              </Select>
            )}
          </Field>
          <Field label="اولویت" error={errors.priority}>
            {(id) => (
              <Select id={id} className="w-full" value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value as TaskPriority })}>
                {meta.data?.priorities.map((p) => <option key={p.value} value={p.value}>{p.label}</option>)}
              </Select>
            )}
          </Field>
        </div>
        <Field label="مهلت (اختیاری)" error={errors.due_at}>
          {(id) => <JalaliDateTimeInput id={id} allowEmpty value={form.due_at} invalid={!!errors.due_at} onChange={(v) => setForm({ ...form, due_at: v })} />}
        </Field>

        <fieldset className="space-y-3">
          <legend className="mb-1.5 text-sm font-medium text-zinc-700 dark:text-zinc-300">مسئول</legend>
          <div className="flex gap-4">
            {meta.data?.assignment_types.map((t) => (
              <label key={t.value} className="flex cursor-pointer items-center gap-2 text-sm">
                <input
                  type="radio"
                  name="assignment_type"
                  className="accent-brand-600"
                  checked={form.assignment_type === t.value}
                  onChange={() => setForm({ ...form, assignment_type: t.value })}
                />
                {t.label}
              </label>
            ))}
          </div>
          {form.assignment_type === "department" && (
            <p className="text-xs text-zinc-500">همه اعضای فعلی دپارتمان (و اعضایی که بعداً اضافه شوند) این تسک را می‌بینند و می‌توانند روی آن کار کنند.</p>
          )}
          {form.assignment_type === "users" && (
            <div className="rounded-lg border border-zinc-200 p-3 dark:border-zinc-800">
              {form.department_id === "" && <p className="text-sm text-zinc-500">ابتدا دپارتمان را انتخاب کنید.</p>}
              {members.isLoading && <Skeleton className="h-16" />}
              {members.data?.length === 0 && <p className="text-sm text-zinc-500">این دپارتمان عضو فعالی ندارد.</p>}
              <div className="grid gap-2 sm:grid-cols-2">
                {members.data?.map((m) => (
                  <Checkbox
                    key={m.id}
                    label={m.full_name}
                    checked={form.assignee_ids.includes(m.id)}
                    onChange={(on) =>
                      setForm((f) => ({
                        ...f,
                        assignee_ids: on ? [...f.assignee_ids, m.id] : f.assignee_ids.filter((x) => x !== m.id),
                      }))
                    }
                  />
                ))}
              </div>
              {errors.assignee_ids?.map((msg) => <p key={msg} className="mt-2 text-xs text-red-600 dark:text-red-400">{msg}</p>)}
            </div>
          )}
        </fieldset>
      </form>
    </Modal>
  );
}
