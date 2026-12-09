import type { NextConfig } from "next";

const backend = process.env.VIHANG_API_ORIGIN ?? "http://127.0.0.1:8765";

const config: NextConfig = {
  devIndicators: false,
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${backend}/api/:path*` }];
  },
};

export default config;
