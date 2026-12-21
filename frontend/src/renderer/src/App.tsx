import { useEffect, useState } from "react";
import Sidebar, { type SidebarProject } from "./components/Sidebar";
import MessageComposer, { type AgentRequest } from "./components/MessageComposer";
import type { ChatMessage, Project, RepoPilotApi } from "../../preload";

const api: RepoPilotApi = window.repoPilot;

function projectView(project: Project): SidebarProject {
  return { id: project.id, name: project.name, path: project.repository_path, sessions: [] };
}

function folderName(path: string) {
  return path.replace(/[\\/]+$/, "").split(/[\\/]/).pop() || path;
}

async function loadWorkspace() {
  const defaultPath = await api.getDefaultRepository();
  const stored = await api.listProjects();
  let defaultProject = stored.find(p => p.repository_path === defaultPath);
  if (!defaultProject) {
    defaultProject = await api.createProject({ name: folderName(defaultPath), repository_path: defaultPath });
    stored.push(defaultProject);
  }
  const projects = await Promise.all(stored.map(async p => ({
    ...projectView(p), sessions: await api.listSessions(p.id)
  })));
  return { projects, defaultProjectId: defaultProject.id };
}

let workspaceLoad: ReturnType<typeof loadWorkspace> | undefined;

export default function App() {
  const [projects, setProjects] = useState<SidebarProject[]>([]);
  const [defaultProjectId, setDefaultProjectId] = useState<string | null>(null);
  const [activeProjectId, setActiveProjectId] = useState<string | null>(null);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Record<string, ChatMessage[]>>({});
  const [loadingSession, setLoadingSession] = useState<string | null>(null);
  const [sendingSession, setSendingSession] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    workspaceLoad ??= loadWorkspace().finally(() => { workspaceLoad = undefined; });
    void workspaceLoad.then(({ projects: loaded, defaultProjectId: id }) => {
      if (cancelled) return;
      setProjects(loaded);
      setDefaultProjectId(id);
      setActiveProjectId(id);
    }).catch(e => { if (!cancelled) setError(String(e)); });
    return () => { cancelled = true; };
  }, []);

  useEffect(() => {
    if (!activeSessionId) return;
    const id = activeSessionId;
    let cancelled = false;
    setLoadingSession(id);
    void api.listMessages(id).then((items: ChatMessage[]) => {
      if (!cancelled) setMessages(current => ({ ...current, [id]: items }));
    }).catch((e: unknown) => { if (!cancelled) setError(String(e)); })
      .finally(() => { if (!cancelled) setLoadingSession(null); });
    return () => { cancelled = true; };
  }, [activeSessionId]);

  async function chooseRepository() {
    try {
      const path = await api.selectRepository();
      if (!path) return;
      let project = projects.find(p => p.path === path);
      if (!project) {
        const created = await api.createProject({ name: folderName(path), repository_path: path });
        project = { ...projectView(created), sessions: await api.listSessions(created.id) };
        const added = project;
        setProjects(current => [...current, added]);
      }
      setError(null);
      setActiveProjectId(project.id);
      setActiveSessionId(null);
    } catch (e) { setError(String(e)); }
  }

  async function createSession(projectId: string | null) {
    if (!projectId) { await chooseRepository(); return; }
    try {
      const session = await api.createSession(projectId);
      setProjects(current => current.map(p => p.id === projectId ? { ...p, sessions: [session, ...p.sessions] } : p));
      setMessages(current => ({ ...current, [session.id]: [] }));
      setError(null);
      setActiveProjectId(projectId);
      setActiveSessionId(session.id);
    } catch (e) { setError(String(e)); }
  }

  function selectSession(projectId: string, sessionId: string) {
    setError(null);
    setActiveProjectId(projectId);
    setActiveSessionId(sessionId);
  }

  const activeProject = projects.find(p => p.id === activeProjectId);
  const activeSession = activeProject?.sessions.find(s => s.id === activeSessionId);
  const visibleMessages = activeSessionId ? messages[activeSessionId] ?? [] : [];

  async function handleSend(request: AgentRequest) {
    if (!activeSessionId || sendingSession) return;
    const id = activeSessionId;
    setSendingSession(id);
    setError(null);
    const optimistic: ChatMessage = { id: `pending-${Date.now()}`, role: "user", content: request.user_query, metadata: null };
    setMessages(current => ({ ...current, [id]: [...(current[id] ?? []), optimistic] }));
    try {
      await api.sendMessage(id, request.user_query);
    } catch (e) { setError(String(e)); }
    finally {
      try {
        const saved = await api.listMessages(id);
        setMessages(current => ({ ...current, [id]: saved }));
      } catch (e) { setError(String(e)); }
      setSendingSession(null);
    }
  }

  return <main className="app-shell">
    <Sidebar projects={projects} activeProjectId={activeProjectId} defaultProjectId={defaultProjectId}
      activeSessionId={activeSessionId} onNewChat={id => void createSession(id)}
      onSelectProject={id => { setActiveProjectId(id); setActiveSessionId(null); setError(null); }}
      onSelectSession={selectSession} onAddProject={() => void chooseRepository()} />
    <section className="main-panel">
      <header className="topbar"><div className="crumb">Workspace <span>/</span> {activeProject?.name ?? "No project selected"}</div>
        <button className="change-project" onClick={() => void chooseRepository()}>{activeProject ? "Change project" : "Select project"}</button></header>
      <div className="welcome">
        {error && <div role="alert" className="chat-error">{error}</div>}
        {activeSession ? <>
          <div className="eyebrow">PROJECT CHAT · {activeProject?.name}</div>
          <h1>{activeSession.title}</h1>
          {loadingSession === activeSessionId ? <p>Loading messages…</p> : visibleMessages.length === 0 ?
            <div className="chat-placeholder"><div className="placeholder-icon">✳</div><strong>Ready when you are</strong><span>Write a message below to start.</span></div> :
            <div className="chat-messages" aria-live="polite">
              {visibleMessages.map(m => <article key={m.id} className={`chat-message ${m.role === "user" ? "user-message" : "assistant-message"}`}>
                <strong>{m.role === "user" ? "You" : "RepoPilot"}</strong><p>{m.content}</p>
                {m.metadata?.tools_used && <details><summary>Tools used ({m.metadata.tools_used.length})</summary><ul>{m.metadata.tools_used.map((t, i) => <li key={i}>{t}</li>)}</ul></details>}
                {m.metadata?.files_read && <details><summary>Files read ({m.metadata.files_read.length})</summary><ul>{m.metadata.files_read.map((f, i) => <li key={i}>{f}</li>)}</ul></details>}
              </article>)}
              {sendingSession === activeSessionId && <p>Agent is working…</p>}
            </div>}
          {activeProject && <MessageComposer key={activeSession.id} directory={activeProject.path} sessionId={activeSession.id}
            modelSelectionEnabled={false} sessionIdEnabled={false} selectedModel="" onModelChange={() => {}} onSend={handleSend} />}
        </> : <>
          <div className="eyebrow">LOCAL AI SOFTWARE ENGINEERING</div>
          <h1>What should we<br /><span>build or fix</span> today?</h1>
          <p>Select a code repository, then start a chat to explore questions about its code.</p>
          <button className="select-button" onClick={() => void chooseRepository()}><span>＋</span> {activeProject ? "Change repository folder" : "Select repository folder"}</button>
          {activeProject && <button className="select-button start-chat-button" onClick={() => void createSession(activeProject.id)}>Start chat</button>}
          {activeProject && <div className="repo-card"><div className="repo-icon">⌘</div><div className="repo-details"><strong>{activeProject.name}</strong><code>{activeProject.path}</code></div><span className="connected">Selected</span></div>}
          <div className="capabilities"><div><b>01</b><span>Understand codebases</span></div><div><b>02</b><span>Plan code changes</span></div><div><b>03</b><span>Test and review</span></div></div>
        </>}
      </div>
      <footer className="footer"><span>RepoPilot · Phase 1</span><span>{sendingSession ? "Agent is working…" : "Local agent"}</span></footer>
    </section>
  </main>;
}
