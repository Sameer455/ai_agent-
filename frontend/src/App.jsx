import { useState } from "react";
import { analyzeResume } from "./api";
import { isLoggedIn, logout, getFullName } from "./auth";
import LoginPage from "./components/LoginPage";
import Header from "./components/Header";
import ConfigPanel from "./components/ConfigPanel";
import UploadArea from "./components/UploadArea";
import ScoreCards from "./components/ScoreCards";
import ScoreBreakdown from "./components/ScoreBreakdown";
import SkillAnalysis from "./components/SkillAnalysis";
import ExtractedProfile from "./components/ExtractedProfile";
import LLMAnalysis from "./components/LLMAnalysis";
import RawJson from "./components/RawJson";

export default function App() {
  const [loggedIn, setLoggedIn] = useState(isLoggedIn());

  // Show login page if not authenticated
  if (!loggedIn) {
    return <LoginPage onLogin={() => setLoggedIn(true)} />;
  }

  // ── Config state ──────────────────────────────────────
  const [llmProvider, setLlmProvider] = useState("ollama");
  const [groqApiKey, setGroqApiKey] = useState("");
  const [openaiApiKey, setOpenaiApiKey] = useState("");
  const [enableLlm, setEnableLlm] = useState(true);
  const [requiredExperience, setRequiredExperience] = useState(2.0);

  // ── Input state ───────────────────────────────────────
  const [resumeFile, setResumeFile] = useState(null);
  const [jdText, setJdText] = useState("");

  // ── Pipeline state ────────────────────────────────────
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  // ── Submit handler ────────────────────────────────────
  const handleAnalyze = async () => {
    setError("");

    if (!resumeFile) {
      setError("Please upload a resume (PDF) to continue.");
      return;
    }
    if (!jdText.trim()) {
      setError("Please paste a job description to continue.");
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const data = await analyzeResume({
        resumeFile,
        jdText,
        requiredExperience,
        llmProvider,
        enableLlm,
        groqApiKey,
        openaiApiKey,
      });
      setResult(data);
    } catch (err) {
      setError(`❌ Pipeline error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950">
      {/* Ambient background glow */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <div className="absolute top-0 left-1/4 w-[600px] h-[600px] bg-indigo-600/5 rounded-full blur-[120px]" />
        <div className="absolute bottom-0 right-1/4 w-[500px] h-[500px] bg-purple-600/5 rounded-full blur-[120px]" />
      </div>

      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {/* Logout bar */}
        <div className="flex justify-end items-center mb-2 gap-3">
          <span className="text-slate-500 text-sm">👤 {getFullName() || "User"}</span>
          <button
            id="logout-btn"
            onClick={() => { logout(); setLoggedIn(false); }}
            className="text-xs text-slate-400 hover:text-red-400 border border-slate-700 hover:border-red-500/50 rounded-lg px-3 py-1.5 transition-all"
          >
            Logout
          </button>
        </div>
        <Header />

        <div className="grid grid-cols-1 lg:grid-cols-[280px_1fr] gap-6">
          {/* Sidebar */}
          <div className="order-2 lg:order-1">
            <div className="lg:sticky lg:top-6">
              <ConfigPanel
                llmProvider={llmProvider}
                setLlmProvider={setLlmProvider}
                groqApiKey={groqApiKey}
                setGroqApiKey={setGroqApiKey}
                openaiApiKey={openaiApiKey}
                setOpenaiApiKey={setOpenaiApiKey}
                enableLlm={enableLlm}
                setEnableLlm={setEnableLlm}
                requiredExperience={requiredExperience}
                setRequiredExperience={setRequiredExperience}
              />
            </div>
          </div>

          {/* Main Content */}
          <main className="order-1 lg:order-2 space-y-6">
            <UploadArea
              resumeFile={resumeFile}
              setResumeFile={setResumeFile}
              jdText={jdText}
              setJdText={setJdText}
            />

            {/* Error Banner */}
            {error && (
              <div className="rounded-xl bg-red-500/10 border border-red-500/30 px-5 py-3.5 text-sm text-red-300">
                {error}
              </div>
            )}

            {/* Analyze Button */}
            <button
              id="analyze-btn"
              onClick={handleAnalyze}
              disabled={loading}
              className={`w-full py-4 rounded-xl font-semibold text-base transition-all duration-300 cursor-pointer ${
                loading
                  ? "bg-slate-700 text-slate-400 cursor-not-allowed"
                  : "bg-gradient-to-r from-indigo-600 to-purple-600 text-white hover:from-indigo-500 hover:to-purple-500 shadow-lg shadow-indigo-600/25 animate-pulse-glow hover:shadow-indigo-500/40"
              }`}
            >
              {loading ? (
                <span className="flex items-center justify-center gap-3">
                  <svg
                    className="animate-spin-slow h-5 w-5"
                    viewBox="0 0 24 24"
                    fill="none"
                  >
                    <circle
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="3"
                      strokeDasharray="31.4 31.4"
                      strokeLinecap="round"
                    />
                  </svg>
                  Analyzing — extracting, embedding, and reasoning...
                </span>
              ) : (
                "🚀 Analyze Resume"
              )}
            </button>

            {/* ── Results ────────────────────────────────── */}
            {result && (
              <div className="space-y-6 pt-2">
                <div className="flex items-center gap-3 mb-2">
                  <div className="h-px flex-1 bg-gradient-to-r from-transparent via-indigo-500/50 to-transparent" />
                  <h2 className="text-xl font-bold text-white tracking-tight">
                    📊 Analysis Results
                  </h2>
                  <div className="h-px flex-1 bg-gradient-to-r from-transparent via-indigo-500/50 to-transparent" />
                </div>

                <ScoreCards result={result} />
                <ScoreBreakdown result={result} />
                <SkillAnalysis result={result} />
                <ExtractedProfile result={result} />

                {enableLlm && result.llm_analysis && (
                  <LLMAnalysis analysis={result.llm_analysis} />
                )}

                <RawJson result={result} />
              </div>
            )}
          </main>
        </div>

        {/* Footer */}
        <footer className="mt-12 pb-6 text-center">
          <p className="text-xs text-slate-600">
            AI ATS Analyzer · Built with FastAPI + React + LangChain
          </p>
        </footer>
      </div>
    </div>
  );
}
