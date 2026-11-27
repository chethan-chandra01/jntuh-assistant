import { useEffect, useRef, useState } from "react";

export default function ChatInput({ onSend, disabled }) {
  const [text, setText] = useState("");
  const textareaRef = useRef(null);

  // grow the textarea with its content (up to the CSS max-height)
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${el.scrollHeight}px`;
  }, [text]);

  function submit() {
    if (disabled || !text.trim()) return;
    onSend(text);
    setText("");
  }

  function handleKeyDown(e) {
    // Enter sends, Shift+Enter inserts a new line
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      submit();
    }
  }

  return (
    <div className="chat-input">
      <textarea
        ref={textareaRef}
        rows={1}
        value={text}
        maxLength={2000}
        placeholder="Ask about syllabus, regulations, subjects..."
        aria-label="Your question"
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={disabled}
      />
      <button type="button" onClick={submit} disabled={disabled || !text.trim()}>
        Send
      </button>
    </div>
  );
}
