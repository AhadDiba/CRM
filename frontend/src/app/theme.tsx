import { useEffect } from "react";

import { api } from "@/lib/api";
import type { Theme } from "@/lib/types";

import { useAuth } from "./auth";

const STORAGE_KEY = "crm-theme";

export function applyTheme(theme: Theme) {
  const dark =
    theme === "dark" || (theme === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.classList.toggle("dark", dark);
  try {
    localStorage.setItem(STORAGE_KEY, theme);
  } catch {
    /* ذخیره محلی در دسترس نیست؛ تم از پروفایل کاربر خوانده می‌شود */
  }
}

/** تم ذخیره‌شده در پروفایل کاربر را اعمال می‌کند و به تغییر تم سیستم در حالت «مطابق سیستم» واکنش نشان می‌دهد. */
export function ThemeSync() {
  const { me } = useAuth();
  const theme = me?.theme ?? "system";
  useEffect(() => {
    applyTheme(theme);
    if (theme !== "system") return;
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    const listener = () => applyTheme("system");
    mq.addEventListener("change", listener);
    return () => mq.removeEventListener("change", listener);
  }, [theme]);
  return null;
}

export async function saveTheme(theme: Theme) {
  applyTheme(theme);
  await api.put("auth/me/theme", { theme });
}
