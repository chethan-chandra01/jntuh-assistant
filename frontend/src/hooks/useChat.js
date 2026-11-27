import { useCallback, useState } from "react";
import { sendChatMessage } from "../api/chatApi";

const WELCOME_MESSAGE = {
  id: "welcome",
  role: "assistant",
  content: "Hello! 👋 How can I help you today? Ask me about JNTUH syllabus, subjects or academic regulations.",
  sources: [],
};

let nextId = 1;
const newId = () => `m${nextId++}`;

export function useChat() {
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [loading, setLoading] = useState(false);

  const sendMessage = useCallback(
    async (text) => {
      const question = text.trim();
      if (!question || loading) return; // ignore empty input and double sends

      setMessages((prev) => [...prev, { id: newId(), role: "user", content: question }]);
      setLoading(true);

      try {
        const data = await sendChatMessage(question);
        setMessages((prev) => [
          ...prev,
          { id: newId(), role: "assistant", content: data.answer, sources: data.sources || [] },
        ]);
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          { id: newId(), role: "assistant", content: err.message, sources: [], isError: true },
        ]);
      } finally {
        setLoading(false);
      }
    },
    [loading]
  );

  return { messages, loading, sendMessage };
}
