import { getToken } from "./auth";

const API_BASE = "http://localhost:8000";

/**
 * Calls the FastAPI `/api/analyze` endpoint with multipart form data.
 *
 * @param {Object} params
 * @param {File}   params.resumeFile        - The PDF resume file object
 * @param {string} params.jdText            - Job description text
 * @param {number} params.requiredExperience - Required years of experience
 * @param {string} params.llmProvider       - "groq" | "openai" | "ollama"
 * @param {boolean} params.enableLlm        - Whether to run LLM analysis
 * @param {string} params.groqApiKey        - Optional Groq API key override
 * @param {string} params.openaiApiKey      - Optional OpenAI API key override
 * @returns {Promise<Object>} The analysis result JSON
 */
export async function analyzeResume({
  resumeFile,
  jdText,
  requiredExperience = 2.0,
  llmProvider = "ollama",
  enableLlm = true,
  groqApiKey = "",
  openaiApiKey = "",
}) {
  const formData = new FormData();
  formData.append("resume", resumeFile);
  formData.append("jd_text", jdText);
  formData.append("required_experience", requiredExperience.toString());
  formData.append("llm_provider", llmProvider);
  formData.append("enable_llm", enableLlm.toString());
  formData.append("groq_api_key", groqApiKey);
  formData.append("openai_api_key", openaiApiKey);

  const response = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${getToken()}`   // JWT token required by backend
    },
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Server error: ${response.status}`);
  }

  return response.json();
}

export async function getHistory() {
  const response = await fetch(`${API_BASE}/api/history`, {
    headers: { "Authorization": `Bearer ${getToken()}` },
  });
  if (!response.ok) throw new Error("Failed to fetch history");
  return response.json();
}

