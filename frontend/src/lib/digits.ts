const FA = "۰۱۲۳۴۵۶۷۸۹";
const AR = "٠١٢٣٤٥٦٧٨٩";

/** ارقام لاتین را برای نمایش به فارسی تبدیل می‌کند. */
export function toFaDigits(value: string | number): string {
  return String(value).replace(/[0-9]/g, (d) => FA[Number(d)]);
}

/** ارقام فارسی و عربی ورودی کاربر را پیش از ارسال به لاتین تبدیل می‌کند. */
export function toEnDigits(value: string): string {
  return value
    .replace(/[۰-۹]/g, (d) => String(FA.indexOf(d)))
    .replace(/[٠-٩]/g, (d) => String(AR.indexOf(d)));
}

const numberFormat = new Intl.NumberFormat("fa-IR");

export function formatNumber(value: number): string {
  return numberFormat.format(value);
}
