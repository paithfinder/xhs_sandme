export function formatNumber(value: unknown) {
  if (value === null || value === undefined || value === "") return "--";
  const numericValue = typeof value === "number" ? value : Number(value);
  if (Number.isNaN(numericValue)) return String(value);
  return new Intl.NumberFormat("zh-CN").format(numericValue);
}

export function formatPercent(value: number, digits = 1) {
  return `${(value * 100).toFixed(digits)}%`;
}

export function sentence(value: string | null | undefined, fallback = "--") {
  return value && value.trim() ? value : fallback;
}
