
import {
  BookOpen,
  Clock3,
  MessageSquare,
  Plus,
  Settings,
  Snowflake,
  WifiOff,
} from "lucide-react";

export default function Sidebar({
  history,
  activeChat,
  onNewChat,
  onSelectChat,
}) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">
          <Snowflake size={23} strokeWidth={1.8} />
        </div>

        <div className="brand-copy">
          <strong>Polar Librarian</strong>
          <span>Research assistant</span>
        </div>
      </div>

      <button className="new-chat-button" onClick={onNewChat}>
        <Plus size={17} />
        New conversation
      </button>

      <div className="side-label">WORKSPACE</div>

      <button className="nav-item selected">
        <MessageSquare size={17} />
        Chat assistant
      </button>

      <button className="nav-item">
        <BookOpen size={17} />
        Knowledge library
        <span className="nav-soon">Soon</span>
      </button>

      <div className="history-heading">
        <Clock3 size={14} />
        RECENT CONVERSATIONS
      </div>

      <div className="history-list">
        {history.length ? (
          history.map((item) => (
            <button
              className={`history-item ${
                activeChat === item.id ? "current" : ""
              }`}
              key={item.id}
              onClick={() => onSelectChat(item.id)}
            >
              <MessageSquare size={14} />
              <span>{item.title}</span>
            </button>
          ))
        ) : (
          <p className="empty-history">
            Your conversations will appear here.
          </p>
        )}
      </div>

      <div className="sidebar-bottom">
        <div className="offline-card">
          <span className="offline-icon">
            <WifiOff size={16} />
          </span>

          <div>
            <strong>Offline workspace</strong>
            <span>Demo interface</span>
          </div>

          <span className="status-dot" />
        </div>

        <button className="nav-item settings-item">
          <Settings size={17} />
          Settings
        </button>
      </div>
    </aside>
  );
}
