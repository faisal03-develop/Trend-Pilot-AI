import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

export function createNextEslintConfig() {
  return [...nextVitals, ...nextTs];
}
