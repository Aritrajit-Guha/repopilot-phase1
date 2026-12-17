import { useState, type FormEvent } from "react";

export type AgentRequest = {
  user_query: string;
  file_path: string;
  session_id?: string;
  model?: { name: string };
};

const MODELS = [
  { id: "gemini-3.5-flash-lite", label: "Gemini 3.5 Flash Lite" },
  { id: "gemini-2.5-flash", label: "Gemini 2.5 Flash" }
];

type MessageComposerProps = {
  directory: string;
  sessionId: string;
  modelSelectionEnabled: boolean;
  sessionIdEnabled: boolean;
  selectedModel: string;
  onModelChange: (model: string) => void;
  onSend: (request: AgentRequest) => void;
};

export default function MessageComposer({ directory, sessionId, modelSelectionEnabled, sessionIdEnabled, selectedModel, onModelChange, onSend }: MessageComposerProps) {
  const [message, setMessage] = useState("");

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const userQuery = message.trim();
    if (!userQuery) return;

    onSend({
      user_query: userQuery,
      file_path: directory,
      ...(sessionIdEnabled ? { session_id: sessionId } : {}),
      ...(modelSelectionEnabled ? { model: { name: selectedModel } } : {})
    });
    setMessage("");
  }

  return <form className="message-composer" onSubmit={submit}>
    {modelSelectionEnabled && <label className="composer-model">Model
      <select value={selectedModel} onChange={(event) => onModelChange(event.target.value)}>
        {MODELS.map((model) => <option key={model.id} value={model.id}>{model.label}</option>)}
      </select>
    </label>}
    <div className="composer-input-row">
      <textarea aria-label="Message" placeholder="Ask about this repository..." value={message} onChange={(event) => setMessage(event.target.value)} rows={3} />
      <button type="submit" disabled={!message.trim()}>Send</button>
    </div>
  </form>;
}
