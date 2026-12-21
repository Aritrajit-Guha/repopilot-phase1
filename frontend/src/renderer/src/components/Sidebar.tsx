import type { ReactNode } from "react";

export type SidebarProject = {
  id: string;
  name: string;
  path: string;
  sessions: { id: string; title: string }[];
};

type SidebarProps = {
  projects: SidebarProject[];
  activeProjectId: string | null;
  defaultProjectId: string | null;
  activeSessionId: string | null;
  onNewChat: (projectId: string | null) => void;
  onSelectProject: (projectId: string) => void;
  onSelectSession: (projectId: string, sessionId: string) => void;
  onAddProject: () => void;
};

function Section({ title, action, children }: { title: string; action?: ReactNode; children: ReactNode }) {
  return <section className="sidebar-section"><div className="sidebar-section-heading"><span>{title}</span>{action}</div>{children}</section>;
}

export default function Sidebar({ projects, activeProjectId, defaultProjectId, activeSessionId, onNewChat, onSelectProject, onSelectSession, onAddProject }: SidebarProps) {
  const defaultProject = projects.find((project) => project.id === defaultProjectId);
  const otherProjects = projects.filter((project) => project.id !== defaultProjectId);

  return (
    <aside className="sidebar">
      <div className="brand"><span className="brand-mark">R</span> RepoPilot</div>
      <button className="new-task" onClick={() => onNewChat(activeProjectId ?? defaultProjectId)}><span>＋</span> New chat</button>

      <Section title="PROJECTS" action={<button className="icon-button" aria-label="Add project folder" title="Add project folder" onClick={onAddProject}>＋</button>}>
        {defaultProject && <>
          <button className={`project-row ${activeProjectId === defaultProject.id ? "selected" : ""}`} title={defaultProject.path} onClick={() => onSelectProject(defaultProject.id)}><span className="project-glyph">⌘</span><span className="project-name">{defaultProject.name}</span><span className="default-tag">DEFAULT</span></button>
          <div className="session-list">
            {defaultProject.sessions.map((session) => <button key={session.id} className={`session-row ${activeSessionId === session.id ? "selected" : ""}`} onClick={() => onSelectSession(defaultProject.id, session.id)}><span>◷</span>{session.title}</button>)}
            {defaultProject.sessions.length === 0 && <div className="empty-sessions">No chats yet</div>}
          </div>
        </>}
        {otherProjects.map((project) => <div className="other-project" key={project.id}>
          <button className={`project-row ${activeProjectId === project.id ? "selected" : ""}`} title={project.path} onClick={() => onSelectProject(project.id)}><span className="project-glyph">⌘</span><span className="project-name">{project.name}</span></button>
          {project.sessions.map((session) => <button key={session.id} className={`session-row ${activeSessionId === session.id ? "selected" : ""}`} onClick={() => onSelectSession(project.id, session.id)}><span>◷</span>{session.title}</button>)}
          <button className="project-chat" onClick={() => onNewChat(project.id)}>＋ Chat in this project</button>
        </div>)}
        {!defaultProject && projects.length === 0 && <div className="sidebar-empty">Add a folder to get started.</div>}
      </Section>

      <div className="sidebar-bottom"><div className="status-dot" /> Local-first workspace</div>
    </aside>
  );
}
