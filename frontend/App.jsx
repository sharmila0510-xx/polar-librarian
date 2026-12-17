
import { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";
import { askQuestion, uploadPDF, deleteDocument } from "./api";
import "./App.css";

const starterPrompts = [
  {
    title: "Power system failure",
    description: "What should I do if station power fails?",
    icon: "zap",
  },
  {
    title: "Equipment safety",
    description: "What checks should I do before operating equipment?",
    icon: "shield",
  },
  {
    title: "Emergency response",
    description: "Where can I find emergency procedures?",
    icon: "siren",
  },
  {
    title: "Antarctic Treaty",
    description: "What environmental rules apply in Antarctica?",
    icon: "book",
  },
];

function App() {
  const [messages, setMessages] = useState([]);
  const [activeChat, setActiveChat] = useState("new");
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState([]);

  // Dark / Light mode
  const [darkMode, setDarkMode] = useState(() => {
    return localStorage.getItem("polar-theme") === "dark";
  });

  useEffect(() => {
    localStorage.setItem(
      "polar-theme",
      darkMode ? "dark" : "light"
    );
  }, [darkMode]);

  function startNewChat() {
    setMessages([]);
    setActiveChat("new");
  }

  async function sendMessage(text) {
    const clean = text.trim();

    if (!clean || loading) return;

    const userMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: clean,
    };

    setMessages((current) => [...current, userMessage]);
    setLoading(true);

    if (activeChat === "new") {
      setHistory((current) => [
        {
          id: userMessage.id,
          title: clean.slice(0, 30),
        },
        ...current,
      ]);

      setActiveChat(userMessage.id);
    }

    try {
      const data = await askQuestion(clean);

      console.log("Backend response:", data);

      const reply = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: data.answer || "Not in the library.",
        sources: data.sources || [],
        safety_mode: data.safety_mode || false,
        safety_notice: data.safety_notice || "",
      };

      setMessages((current) => [...current, reply]);
    } catch (error) {
      console.error("Backend connection error:", error);

      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: `Connection error: ${error.message}`,
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  async function handleUpload(file) {
    if (!file) return;

    if (
      file.type !== "application/pdf" &&
      !file.name.toLowerCase().endsWith(".pdf")
    ) {
      alert("Please select a PDF file.");
      return;
    }

    setUploading(true);

    try {
      const result = await uploadPDF(file);

      setUploadedFiles((current) => {
        const exists = current.some(
          (item) => item.name === file.name
        );

        if (exists) return current;

        return [
          ...current,
          {
            name: file.name,
            pages: result.total_pages,
          },
        ];
      });

      alert(`${file.name} uploaded and extracted successfully!`);
    } catch (error) {
      console.error("PDF upload error:", error);
      alert(`PDF upload failed: ${error.message}`);
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(filename) {
    console.log("Delete button clicked:", filename);

    const confirmed = window.confirm(
      `Are you sure you want to delete ${filename}?`
    );

    if (!confirmed) return;

    try {
      await deleteDocument(filename);

      setUploadedFiles((current) =>
        current.filter((file) => file.name !== filename)
      );

      alert(`${filename} deleted successfully!`);
    } catch (error) {
      console.error("Delete error:", error);
      alert(`Failed to delete PDF: ${error.message}`);
    }
  }

  return (
    <div
      className={`app-shell ${
        darkMode ? "dark-theme" : "light-theme"
      }`}
    >
      <Sidebar
        history={history}
        activeChat={activeChat}
        onNewChat={startNewChat}
        onSelectChat={() => {}}
      />

      <ChatWindow
        messages={messages}
        prompts={starterPrompts}
        onSend={sendMessage}
        onUpload={handleUpload}
        uploading={uploading}
        uploadedFiles={uploadedFiles}
        onDelete={handleDelete}
        darkMode={darkMode}
        onToggleTheme={() =>
          setDarkMode((current) => !current)
        }
      />

      {loading && (
        <div className="loading-message">
          Searching local library...
        </div>
      )}
    </div>
  );
}

export default App;
