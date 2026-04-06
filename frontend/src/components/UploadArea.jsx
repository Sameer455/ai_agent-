import { useRef } from "react";

export default function UploadArea({
  resumeFile,
  setResumeFile,
  jdText,
  setJdText,
}) {
  const fileInputRef = useRef(null);

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type === "application/pdf") {
      setResumeFile(file);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      {/* Resume Upload */}
      <div>
        <h3 className="text-base font-semibold text-slate-300 mb-3 flex items-center gap-2">
          <span>📄</span> Upload Resume
        </h3>
        <div
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onClick={() => fileInputRef.current?.click()}
          className="glass rounded-xl p-8 text-center cursor-pointer border-2 border-dashed border-slate-700 hover:border-indigo-500/50 transition-all duration-300 group"
        >
          <input
            ref={fileInputRef}
            id="resume-upload"
            type="file"
            accept=".pdf"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files[0];
              if (file) setResumeFile(file);
            }}
          />

          <div className="text-4xl mb-3 group-hover:scale-110 transition-transform duration-300">
            {resumeFile ? "✅" : "📁"}
          </div>

          {resumeFile ? (
            <div>
              <p className="text-indigo-300 font-medium">{resumeFile.name}</p>
              <p className="text-xs text-slate-500 mt-1">
                {(resumeFile.size / 1024).toFixed(1)} KB
              </p>
            </div>
          ) : (
            <div>
              <p className="text-slate-400 font-medium">Drop your PDF here</p>
              <p className="text-xs text-slate-500 mt-1">
                or click to browse
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Job Description */}
      <div>
        <h3 className="text-base font-semibold text-slate-300 mb-3 flex items-center gap-2">
          <span>📋</span> Job Description
        </h3>
        <textarea
          id="jd-text"
          value={jdText}
          onChange={(e) => setJdText(e.target.value)}
          placeholder="Paste the full job description here..."
          rows={7}
          className="w-full glass rounded-xl px-4 py-3 text-sm text-slate-200 placeholder-slate-500 border border-slate-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent resize-none transition-all"
        />
        {jdText && (
          <p className="text-xs text-slate-500 mt-1.5">
            📝 {jdText.split(/\s+/).filter(Boolean).length} words detected
          </p>
        )}
      </div>
    </div>
  );
}
