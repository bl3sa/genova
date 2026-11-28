import { resolve } from "node:path";
import { defineConfig } from "@playwright/test";

const projectRoot = resolve(__dirname, "..");
const backend = "http://127.0.0.1:38100";
const frontend = "http://127.0.0.1:38180";
const python = process.platform === "win32" ? ".venv\\Scripts\\python.exe" : ".venv/bin/python";

export default defineConfig({
  testDir: "./tests",
  outputDir: resolve(projectRoot, ".runtime", "browser-test-results"),
  expect: { timeout: 8_000 },
  use: {
    baseURL: frontend,
    channel: process.env.PLAYWRIGHT_CHANNEL || (process.platform === "win32" ? "chrome" : undefined),
    viewport: { width: 1440, height: 900 },
  },
  webServer: [
    {
      command: `${python} -m uvicorn browser_app:app --app-dir frontend/tests --host 127.0.0.1 --port 38100`,
      cwd: projectRoot,
      env: { AI_API_KEY: "", NCBI_API_KEY: "", PYTHON_DOTENV_DISABLED: "1" },
      url: `${backend}/health`,
    },
    {
      command: "node ./node_modules/next/dist/bin/next start --hostname 127.0.0.1 --port 38180",
      env: { BACKEND_URL: backend },
      url: frontend,
    },
  ],
});
