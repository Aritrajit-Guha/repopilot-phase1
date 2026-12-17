import { contextBridge, ipcRenderer } from "electron";

const repoPilotApi = {
  selectRepository: (): Promise<string | null> =>
    ipcRenderer.invoke("repository:select"),
  getDefaultRepository: (): Promise<string> =>
    ipcRenderer.invoke("repository:get-default"),
  invokeAgent: (request: { user_query: string; file_path: string }): Promise<{ tools_used: string[]; final_response: string; files_read: string[] }> =>
    ipcRenderer.invoke("agent:invoke", request)
};

contextBridge.exposeInMainWorld("repoPilot", repoPilotApi);

export type RepoPilotApi = typeof repoPilotApi;
