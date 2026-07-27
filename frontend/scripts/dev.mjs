import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const frontendDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const projectDir = path.resolve(frontendDir, "..");
const backendDir = path.join(projectDir, "backend");
const python = path.join(projectDir, "venv", "bin", "python");
const vite = path.join(frontendDir, "node_modules", "vite", "bin", "vite.js");

let backend = null;
let ownsBackend = false;

try {
    const response = await fetch("http://127.0.0.1:8000/health");
    if (!response.ok) throw new Error("Backend health check failed");
    console.log("TalentInsight API is already running.");
} catch {
    backend = spawn(
        python,
        ["-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8000"],
        { cwd: backendDir, stdio: "inherit" },
    );
    ownsBackend = true;
}

const frontend = spawn(process.execPath, [vite], {
    cwd: frontendDir,
    stdio: "inherit",
});

let closing = false;

function shutdown(code = 0) {
    if (closing) return;
    closing = true;
    if (ownsBackend) backend?.kill("SIGTERM");
    frontend.kill("SIGTERM");
    setTimeout(() => process.exit(code), 250);
}

backend?.on("exit", (code) => {
    if (!closing && code !== 0) {
        console.error("\nThe TalentInsight API stopped unexpectedly.");
        shutdown(code || 1);
    }
});

frontend.on("exit", (code) => shutdown(code || 0));
process.on("SIGINT", () => shutdown(0));
process.on("SIGTERM", () => shutdown(0));
