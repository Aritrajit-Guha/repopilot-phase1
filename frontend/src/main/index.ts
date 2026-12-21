import { app, BrowserWindow, dialog, ipcMain } from "electron";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

function createWindow() {
  const window = new BrowserWindow({
    width: 1440,
    height: 920,
    minWidth: 1050,
    minHeight: 700,
    backgroundColor: "#0b1020",
    title: "RepoPilot",
    webPreferences: {
      preload: path.join(__dirname, "../preload/index.js"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true
    }
  });

  if (process.env.ELECTRON_RENDERER_URL) {
    void window.loadURL(process.env.ELECTRON_RENDERER_URL);
  } else {
    void window.loadFile(path.join(__dirname, "../renderer/index.html"));
  }
}

ipcMain.handle("repository:select", async () => {
  const result = await dialog.showOpenDialog({
    title: "Select a local repository",
    properties: ["openDirectory"]
  });

  if (result.canceled || result.filePaths.length === 0) {
    return null;
  }

  return result.filePaths[0];
});

ipcMain.handle("repository:get-default", async () => {
  const defaultPath = path.join(app.getPath("documents"), "RepoPilot");
  await mkdir(defaultPath, { recursive: true });
  return defaultPath;
});

async function backendRequest(pathname: string, body?: unknown) {
  const response = await fetch(`http://127.0.0.1:8000${pathname}`, {
    method: body === undefined ? "GET" : "POST",
    headers: { "Content-Type": "application/json" },
    ...(body === undefined ? {} : { body: JSON.stringify(body) })
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Backend error (${response.status}): ${detail}`);
  }
  return response.json();
}

ipcMain.handle("projects:list", () => backendRequest("/projects"));
ipcMain.handle("projects:create", (_event, body: { name: string; repository_path: string }) => backendRequest("/projects", body));
ipcMain.handle("sessions:list", (_event, id: string) => backendRequest(`/projects/${encodeURIComponent(id)}/sessions`));
ipcMain.handle("sessions:create", (_event, id: string) => backendRequest(`/projects/${encodeURIComponent(id)}/sessions`, { title: "New chat" }));
ipcMain.handle("messages:list", (_event, id: string) => backendRequest(`/sessions/${encodeURIComponent(id)}/messages`));
ipcMain.handle("messages:send", (_event, id: string, user_query: string) => backendRequest(`/sessions/${encodeURIComponent(id)}/messages`, { user_query }));

app.whenReady().then(() => {
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});
