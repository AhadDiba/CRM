import { daysInJalaliMonth, formatDate, jalaliPartsToIso, toJalaliParts } from "@/lib/date";
import { toEnDigits, toFaDigits } from "@/lib/digits";

describe("ارقام", () => {
  it("لاتین را به فارسی تبدیل می‌کند", () => {
    expect(toFaDigits("1405/09/10")).toBe("۱۴۰۵/۰۹/۱۰");
  });
  it("فارسی و عربی را به لاتین تبدیل می‌کند", () => {
    expect(toEnDigits("۱۲٣")).toBe("123");
  });
});

describe("تقویم شمسی", () => {
  it("نوروز ۱۴۰۵ را درست نمایش می‌دهد", () => {
    // ۱ فروردین ۱۴۰۵ = 21 March 2026
    expect(formatDate(new Date(2026, 2, 21, 12))).toBe("۱۴۰۵/۰۱/۰۱");
  });
  it("رفت‌وبرگشت شمسی ↔ ISO بدون تغییر است", () => {
    const iso = jalaliPartsToIso({ year: 1405, month: 9, day: 10, hour: 14, minute: 30 });
    expect(iso).not.toBeNull();
    expect(toJalaliParts(iso!)).toEqual({ year: 1405, month: 9, day: 10, hour: 14, minute: 30 });
  });
  it("روز نامعتبر را رد می‌کند", () => {
    expect(jalaliPartsToIso({ year: 1405, month: 7, day: 31, hour: 0, minute: 0 })).toBeNull();
  });
  it("طول ماه‌ها را درست حساب می‌کند", () => {
    expect(daysInJalaliMonth(1405, 1)).toBe(31);
    expect(daysInJalaliMonth(1405, 7)).toBe(30);
    expect([29, 30]).toContain(daysInJalaliMonth(1405, 12));
  });
});
