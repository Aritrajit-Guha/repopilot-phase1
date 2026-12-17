import { contextBridge, ipcRenderer } from "electron";

const repoPilotApi = {
  selectRepository: (): Promise<string | null> =>
    ipcRenderer.invoke("repository:select")
};

contextBridge.exposeInMainWorld("repoPilot", repoPilotApi);

export type RepoPilotApi = typeof repoPilotApi;
