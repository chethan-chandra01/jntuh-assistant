import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import SourceList from "./SourceList";

// Wide tables (e.g. subject lists) scroll sideways instead of breaking the layout on mobile
const markdownComponents = {
  table: ({ node, ...props }) => (
    <div className="table-wrap">
      <table {...props} />
    </div>
  ),
};

export default function ChatMessage({ message }) {
  const isUser = message.role === "user";

  return (
    <div className={`message ${isUser ? "message-user" : "message-assistant"}`}>
      <div className="avatar" aria-hidden="true">{isUser ? "👤" : "🤖"}</div>
      <div className={`bubble${message.isError ? " bubble-error" : ""}`}>
        {isUser ? (
          <p className="user-text">{message.content}</p>
        ) : message.isError ? (
          <p>⚠️ {message.content}</p>
        ) : (
          <div className="markdown">
            <ReactMarkdown remarkPlugins={[remarkGfm]} components={markdownComponents}>
              {message.content}
            </ReactMarkdown>
          </div>
        )}
        {!isUser && !message.isError && <SourceList sources={message.sources} />}
      </div>
    </div>
  );
}
