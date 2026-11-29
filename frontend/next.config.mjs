// Where the FastAPI backend lives, as seen from the Next server (not from the browser).
// Docker Compose sets this to http://backend:8000.
const backend = process.env.BACKEND_URL || "http://localhost:8000";

export default {
  output: "standalone", // `npm run build` emits a self-contained server.js
  experimental: {
    proxyTimeout: 120_000, // OpenAI can take 10-30 s; default proxy timeout is 30 s
  },
  // The browser only ever calls /api/...; Next forwards those requests to the backend.
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${backend}/api/:path*` }];
  },
};
