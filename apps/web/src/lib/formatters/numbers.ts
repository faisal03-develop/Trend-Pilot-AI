export function formatTrendScore(score: number, spaced = true): string {
  return spaced ? `${score} / 100` : `${score}/100`;
}

export function formatInteger(value: number): string {
  return value.toLocaleString('en-US');
}

export function formatPercent(value: number, decimals = 1): string {
  return `${value.toFixed(decimals)}%`;
}

export function formatCharacterCount(count: number, max = 3000): string {
  return `${count.toLocaleString('en-US')} / ${max.toLocaleString('en-US')} chars`;
}
