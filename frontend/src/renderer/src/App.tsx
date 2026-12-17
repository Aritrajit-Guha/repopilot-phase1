import { useEffect, useState } from "react";
import Sidebar, { type SidebarProject } from "./components/Sidebar";
import MessageComposer, { type AgentRequest } from "./components/MessageComposer";
import { REQUEST_FEATURES } from "./config/requestFeatures";

type AgentResponse = { tools_used: string[]; final_response: string; files_read: string[] };

type ChatSession = { id: string; title: string };

export default function App() {
  const [projects, setProjects] = useState<(SidebarProject & { preferredModel?: string })[]>([]);
  const [defaultProjectId, setDefaultProjectId] = useState<string | null>(null);
  const [activeProjectId, setActiveProjectId] = useState<string | null>(null);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [exchange, setExchange] = useState<{ user: string; response?: AgentResponse } | null>(null);
  const [sending, setSending] = useState(false);
  const [sendError, setSendError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    window.repoPilot.getDefaultRepository().then((defaultPath: string) => {
      if (cancelled) return;
      const name = defaultPath.replace(/[\\/]+$/, "").split(/[\\/]/).pop() || defaultPath;
      const project = { id: "default-project", name, path: defaultPath, sessions: [] };
      setProjects((current) => current.some((item) => item.id === project.id) ? current : [project, ...current]);
      setDefaultProjectId(project.id);
      setActiveProjectId((current) => current ?? project.id);
    });
    return () => { cancelled = true; };
  }, []);

  async function chooseRepository() {
    const selectedPath = await window.repoPilot.selectRepository();
    if (!selectedPath) return;
    const existing = projects.find((project) => project.path === selectedPath);
    if (existing) {
      setActiveProjectId(existing.id);
      return;
    }
    const name = selectedPath.replace(/[\\/]+$/, "").split(/[\\/]/).pop() || selectedPath;
    const project = { id: crypto.randomUUID(), name, path: selectedPath, sessions: [] };
    setProjects((current) => [...current, project]);
    setActiveProjectId(project.id);
    setActiveSessionId(null);
  }

  function createSession(projectId: string | null) {
    if (!projectId) {
      void chooseRepository();
      return;
    }
    const session: ChatSession = { id: crypto.randomUUID(), title: "New chat" };
    setProjects((current) => current.map((project) => project.id === projectId ? { ...project, sessions: [session, ...project.sessions] } : project));
    setActiveProjectId(projectId);
    setActiveSessionId(session.id);
  }

  function selectSession(projectId: string, sessionId: string) {
    setActiveProjectId(projectId);
    setActiveSessionId(sessionId);
  }

  const activeProject = projects.find((project) => project.id === activeProjectId);
  const activeSession = activeProject?.sessions.find((session) => session.id === activeSessionId);

  function setProjectModel(modelId: string) {
    if (!activeProjectId) return;
    setProjects((current) => current.map((project) => project.id === activeProjectId ? { ...project, preferredModel: modelId } : project));
  }

  async function handleSend(request: AgentRequest) {
    if (sending) return;
    setExchange({ user: request.user_query });
    setSendError(null);
    setSending(true);
    try {
      const response = await window.repoPilot.invokeAgent({ user_query: request.user_query, file_path: request.file_path });
      setExchange({ user: request.user_query, response });
    } catch (error) {
      setSendError(error instanceof Error ? error.message : String(error));
    } finally {
      setSending(false);
    }
  }

  return (
    <main className="app-shell">
      <Sidebar projects={projects} activeProjectId={activeProjectId} defaultProjectId={defaultProjectId} activeSessionId={activeSessionId} onNewChat={createSession} onSelectProject={(id) => { setActiveProjectId(id); setActiveSessionId(null); }} onSelectSession={selectSession} onAddProject={() => void chooseRepository()} />
      <section className="main-panel">
        <header className="topbar"><div className="crumb">Workspace <span>/</span> {activeProject?.name ?? "No project selected"}</div><button className="change-project" onClick={() => void chooseRepository()}>{activeProject ? "Change project" : "Select project"}</button></header>
        <div className="welcome">
          {activeSession ? <>
            <div className="eyebrow">PROJECT CHAT · {activeProject?.name}</div>
            <h1>{activeSession.title}</h1>
            <p>Ask a question about this repository.</p>
            {!exchange && <div className="chat-placeholder"><div className="placeholder-icon">✳</div><strong>Ready when you are</strong><span>Write a message below to prepare a request.</span></div>}
            {exchange && <div className="chat-messages"><article className="chat-message user-message"><strong>You</strong><p>{exchange.user}</p></article>
              {sending && <article className="chat-message assistant-message"><strong>RepoPilot</strong><p>Investigating repository…</p></article>}
              {exchange.response && <article className="chat-message assistant-message"><strong>RepoPilot</strong><p>{exchange.response.final_response}</p><details><summary>Tools used ({exchange.response.tools_used.length})</summary><ul>{exchange.response.tools_used.map((tool, i) => <li key={`${tool}-${i}`}>{tool}</li>)}</ul></details><details><summary>Files read ({exchange.response.files_read.length})</summary><ul>{exchange.response.files_read.map((file, i) => <li key={`${file}-${i}`}>{file}</li>)}</ul></details></article>}
            </div>}
            {sendError && <div className="chat-error">{sendError}</div>}
            {activeProject && <MessageComposer directory={activeProject.path} sessionId={activeSession.id} modelSelectionEnabled={REQUEST_FEATURES.MODEL_SELECTION_ENABLED} sessionIdEnabled={REQUEST_FEATURES.SESSION_ID_ENABLED} selectedModel={activeProject.preferredModel ?? "gemini-3.5-flash-lite"} onModelChange={setProjectModel} onSend={handleSend} />}
          </> : <>
            <div className="eyebrow">LOCAL AI SOFTWARE ENGINEERING</div>
            <h1>What should we<br /><span>build or fix</span> today?</h1>
            <p>Select a code repository, then start a chat to explore questions about its code.</p>
            <button className="select-button" onClick={() => void chooseRepository()}><span>＋</span> {activeProject ? "Change repository folder" : "Select repository folder"}</button>
            {activeProject && <button className="select-button start-chat-button" onClick={() => createSession(activeProject.id)}>Start chat</button>}
            {activeProject && <div className="repo-card"><div className="repo-icon">⌘</div><div className="repo-details"><strong>{activeProject.name}</strong><code>{activeProject.path}</code></div><span className="connected">Selected</span></div>}
            <div className="capabilities"><div><b>01</b><span>Understand codebases</span></div><div><b>02</b><span>Plan code changes</span></div><div><b>03</b><span>Test and review</span></div></div>
          </>}
        </div>
        <footer className="footer"><span>RepoPilot · Phase 1</span><span>{sending ? "Agent is working…" : "Local agent"}</span></footer>
      </section>
    </main>
  );
}
