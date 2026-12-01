import { useMutation } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { Button, Field, Input, Modal } from "@/components/ui";
import { useToast } from "@/components/ui/toast";
import { api, ApiError, errorMessage } from "@/lib/api";
import type { UserRow } from "@/lib/types";

export function SetPasswordModal({ user, onClose }: { user: UserRow; onClose: () => void }) {
  const toast = useToast();
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState<string[] | undefined>();

  const save = useMutation({
    mutationFn: () => api.post(`users/${user.id}/set-password`, { password }),
    onSuccess: () => {
      toast.success("رمز عبور جدید ثبت شد. نشست‌های فعال کاربر بسته شد.");
      onClose();
    },
    onError: (err) => {
      setError(err instanceof ApiError ? err.fields.password : undefined);
      toast.error(errorMessage(err));
    },
  });

  function submit(e: FormEvent) {
    e.preventDefault();
    if (password.length < 8) return setError(["رمز عبور باید دست‌کم ۸ کاراکتر باشد."]);
    if (password !== confirm) return setError(["تکرار رمز عبور یکسان نیست."]);
    setError(undefined);
    save.mutate();
  }

  return (
    <Modal
      open
      title={`تعیین رمز عبور برای ${user.full_name}`}
      onClose={onClose}
      footer={
        <>
          <Button type="submit" form="password-form" loading={save.isPending}>ثبت رمز</Button>
          <Button variant="ghost" onClick={onClose}>انصراف</Button>
        </>
      }
    >
      <form id="password-form" onSubmit={submit} className="space-y-4" noValidate>
        <Field label="رمز عبور جدید" error={error}>
          {(id) => <Input id={id} dir="ltr" type="password" autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} />}
        </Field>
        <Field label="تکرار رمز عبور">
          {(id) => <Input id={id} dir="ltr" type="password" autoComplete="new-password" value={confirm} onChange={(e) => setConfirm(e.target.value)} />}
        </Field>
      </form>
    </Modal>
  );
}
