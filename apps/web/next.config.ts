import type { NextConfig } from "next";

const backendOrigin = process.env.GOATOCR_INTERNAL_API_ORIGIN?.replace(/\/+$/, "") || "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: `${backendOrigin}/api/:path*`
      },
      {
        source: "/health",
        destination: `${backendOrigin}/health`
      }
    ];
  }
};

export default nextConfig;
