export const env = {
  appName: process.env.NEXT_PUBLIC_APP_NAME ?? 'TrendPilot AI',
  apiUrl: process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1',
  appUrl: process.env.NEXT_PUBLIC_APP_URL ?? 'http://localhost:3000',
  useMockData: process.env.NEXT_PUBLIC_USE_MOCK_DATA === 'true',
} as const;
