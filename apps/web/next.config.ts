import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  transpilePackages: ['@trendpilot/contracts'],
  images: {
    unoptimized: true,
  },
};

export default nextConfig;
