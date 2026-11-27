export default function TypingIndicator() {
  return (
    <div className="message message-assistant" aria-label="Assistant is typing">
      <div className="avatar" aria-hidden="true">🤖</div>
      <div className="bubble typing">
        <span /><span /><span />
      </div>
    </div>
  );
}
