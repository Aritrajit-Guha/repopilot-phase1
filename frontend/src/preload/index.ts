import { contextBridge, ipcRenderer } from "electron";

export type Project = { id: string; name: string; repository_path: string };
export type ChatSession = { id: string; title: string; project_id: string };
export type ChatMessage = { id: string; role: string; content: string; metadata: { tools_used?: string[]; files_read?: string[] } | null };

const repoPilotApi = {
  selectRepository: (): Promise<string | null> =>
    ipcRenderer.invoke("repository:select"),
  getDefaultRepository: (): Promise<string> =>
    ipcRenderer.invoke("repository:get-default"),
  listProjects: (): Promise<Project[]> => ipcRenderer.invoke("projects:list"),
  createProject: (body: { name: string; repository_path: string }): Promise<Project> => ipcRenderer.invoke("projects:create", body),
  listSessions: (id: string): Promise<ChatSession[]> => ipcRenderer.invoke("sessions:list", id),
  createSession: (id: string): Promise<ChatSession> => ipcRenderer.invoke("sessions:create", id),
  listMessages: (id: string): Promise<ChatMessage[]> => ipcRenderer.invoke("messages:list", id),
  sendMessage: (id: string, query: string): Promise<{ message: ChatMessage }> => ipcRenderer.invoke("messages:send", id, query)
};

contextBridge.exposeInMainWorld("repoPilot", repoPilotApi);

export type RepoPilotApi = typeof repoPilotApi;
