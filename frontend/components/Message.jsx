
import { Bot, UserRound, FileText, ShieldAlert } from "lucide-react";

export default function Message({ message }) {
  const isUser = message.role === "user";

  return (
    <article className={`message-row ${isUser ? "user-row" : "assistant-row"}`}>
      <div className={`message-avatar ${isUser ? "user-avatar" : "bot-avatar"}`}>
        {isUser ? <UserRound size={17} /> : <Bot size={18} />}
      </div>

      <div className="message-body">
        <div className="message-author">
          {isUser ? "You" : "Polar Librarian"}
          <span>{isUser ? "You asked" : "Assistant"}</span>
        </div>

        {!isUser && message.safety_mode && (
          <div className="safety-alert">
            <ShieldAlert size={18} />
            <div>
              <strong>SAFETY ALERT</strong>
              <p>
                {message.safety_notice ||
                  "Follow your station's approved emergency procedures. Do not rely on this assistant as a substitute for emergency response."}
              </p>
            </div>
          </div>
        )}

        <div className="message-content">{message.content}</div>

        {message.sources?.length > 0 && (
          <div className="source-list">
            <strong>Sources:</strong>

            {message.sources.map((source, index) => (
              <div
                className="source-item"
                key={`${source.source}-${source.page}-${index}`}
              >
                <span>
                  <FileText size={13} />
                  {source.source} — Page {source.page}
                </span>

                {source.passage && (
                  <p className="source-passage">
                    {source.passage}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </article>
  );
}
