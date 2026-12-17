import { useState } from "react";

export default function App() {
  const [repoPath, setRepoPath] = useState<string | null>(null);

  async function chooseRepository() {
    const selectedPath = await window.repoPilot.selectRepository();
    if (selectedPath) setRepoPath(selectedPath);
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">R</span> RepoPilot</div>
        <button className="new-task" disabled={!repoPath}>＋ New task</button>
        <div className="side-label">WORKSPACE</div>
        <div className="workspace-item">⌘ &nbsp; Repository</div>
        <div className="workspace-item muted">◷ &nbsp; Task history</div>
        <div className="sidebar-bottom">
          <div className="status-dot" /> Local-first workspace
        </div>
      </aside>

      <section className="main-panel">
        <header className="topbar">
          <div className="crumb">Workspace <span>/</span> {repoPath ? "Repository selected" : "No repository"}</div>
          <div className="avatar">RP</div>
        </header>

        <div className="welcome">
          <div className="eyebrow">LOCAL AI SOFTWARE ENGINEERING</div>
          <h1>What should we<br /><span>build or fix</span> today?</h1>
          <p>Choose a local code repository to let RepoPilot understand your project.<br />
            Your files stay on this machine.</p>

          <button className="select-button" onClick={chooseRepository}>
            <span>＋</span> Select repository folder
          </button>

          {repoPath && (
            <div className="repo-card">
              <div className="repo-icon">⌘</div>
              <div className="repo-details">
                <strong>Selected repository</strong>
                <code>{repoPath}</code>
              </div>
              <span className="connected">Selected</span>
            </div>
          )}

          <div className="capabilities">
            <div><b>01</b><span>Understand codebases</span></div>
            <div><b>02</b><span>Plan code changes</span></div>
            <div><b>03</b><span>Test and review</span></div>
          </div>
        </div>

        <footer className="footer">
          <span>RepoPilot · Phase 1</span>
          <span>Agent runtime not connected yet</span>
        </footer>
      </section>
    </main>
  );
}
