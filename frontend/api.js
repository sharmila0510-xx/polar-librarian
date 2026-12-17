
const API_BASE_URL = "http://127.0.0.1:8000";

async function handleResponse(response) {
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || `Server error: ${response.status}`);
  }

  return data;
}

export async function askQuestion(question) {
  try {
    const response = await fetch(`${API_BASE_URL}/ask`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question,
      }),
    });

    return await handleResponse(response);
  } catch (error) {
    console.error("Ask API error:", error);
    throw error;
  }
}

export async function uploadPDF(file) {
  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await fetch(`${API_BASE_URL}/upload`, {
      method: "POST",
      body: formData,
    });

    return await handleResponse(response);
  } catch (error) {
    console.error("Upload API error:", error);
    throw error;
  }
}

export async function deleteDocument(filename) {
  try {
    const response = await fetch(
      `${API_BASE_URL}/documents/${encodeURIComponent(filename)}`,
      {
        method: "DELETE",
      }
    );

    return await handleResponse(response);
  } catch (error) {
    console.error("Delete API error:", error);
    throw error;
  }
}
