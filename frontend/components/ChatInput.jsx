
import { useState } from "react";
import { ArrowUp, Paperclip } from "lucide-react";

export default function ChatInput({
  onSend,
  onUpload,
  uploading = false,
  disabled = false,
}) {
  const [value, setValue] = useState("");

  function submit(event) {
    event.preventDefault();
    if (!value.trim() || disabled) return;
    onSend(value);
    setValue("");
  }

  function handleFile(event) {
    const file = event.target.files[0];

    if (file && onUpload) {
      onUpload(file);
    }

    event.target.value = "";
  }

  return (
    <form className="composer" onSubmit={submit}>
      <textarea
        value={value}
        onChange={(event) => setValue(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === "Enter" && !event.shiftKey) {
            submit(event);
          }
        }}
        placeholder="Ask about station procedures, safety, or the Antarctic Treaty..."
        rows={1}
        aria-label="Write your question"
      />

      <div className="composer-footer">
        <label className="upload-button">
          <Paperclip size={16} />
          <span>{uploading ? "Uploading..." : "Upload PDF"}</span>
          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFile}
            disabled={uploading}
            hidden
          />
        </label>

        <button
          className="send-button"
          type="submit"
          disabled={!value.trim() || disabled}
          aria-label="Send message"
        >
          <ArrowUp size={19} />
        </button>
      </div>
    </form>
  );
}
