
import {
  PanelLeft,
  ShieldCheck,
  FileText,
  Trash2,
} from "lucide-react";

import WelcomeScreen from "./WelcomeScreen";
import Message from "./Message";
import ChatInput from "./ChatInput";
import { useEffect, useRef } from "react";

export default function ChatWindow({
  messages,
  prompts,
  onSend,
  onUpload,
  uploading,
  uploadedFiles = [],
  onDelete,
  darkMode,
  onToggleTheme,
}) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <main className="chat-main">
      <header className="topbar">
        <div className="topbar-left">
          <span className="mobile-brand">
            <PanelLeft size={18} />
          </span>

          <div>
            <strong>Research assistant</strong>
            <span>Antarctic station knowledge base</span>
          </div>
        </div>

        <div className="topbar-actions">
          <div className="topbar-status">
            <span className="status-dot" />
            Local demo
          </div>

          <button
            className="theme-toggle"
            onClick={onToggleTheme}
            aria-label="Toggle light and dark mode"
          >
            {darkMode ? "☀ Light Mode" : "☾ Dark Mode"}
          </button>
        </div>
      </header>

      {uploadedFiles.length > 0 && (
        <div className="uploaded-files">
          <h4>Uploaded Documents ({uploadedFiles.length})</h4>

          {uploadedFiles.map((file, index) => (
            <div
              className="uploaded-file"
              key={`${file.name}-${index}`}
            >
              <FileText size={20} />

              <div className="uploaded-file-info">
                <strong>{file.name}</strong>
                <small>{file.pages} pages</small>
              </div>

              <button
                className="delete-file-button"
                onClick={() => onDelete?.(file.name)}
                title={`Remove ${file.name}`}
                aria-label={`Remove ${file.name}`}
              >
                <Trash2 size={17} />
              </button>
            </div>
          ))}
        </div>
      )}

      <section
        className={`conversation ${
          messages.length ? "has-messages" : ""
        }`}
      >
        {messages.length === 0 ? (
          <WelcomeScreen
            prompts={prompts}
            onChoose={onSend}
          />
        ) : (
          <div className="message-list">
            {messages.map((message) => (
              <Message key={message.id} message={message} />
            ))}

            <div ref={bottomRef} />
          </div>
        )}
      </section>

      <footer className="chat-footer">
        <ChatInput
          onSend={onSend}
          onUpload={onUpload}
          uploading={uploading}
        />

        <div className="footer-disclaimer">
          <ShieldCheck size={13} />
          Demo only · Always follow approved station procedures
          for safety-critical decisions.
        </div>
      </footer>
    </main>
  );
}
