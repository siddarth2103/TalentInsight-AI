import { useEffect, useRef, useState } from "react";
import api from "../services/api";

const MAX_FILE_SIZE = 10 * 1024 * 1024;

function UploadResume({ setResult }) {
    const [file, setFile] = useState(null);
    const [jdFile, setJdFile] = useState(null);
    const [jdReady, setJdReady] = useState(false);
    const [activeJdName, setActiveJdName] = useState("");
    const [loading, setLoading] = useState(false);
    const [jdLoading, setJdLoading] = useState(false);
    const [dragging, setDragging] = useState(false);
    const [error, setError] = useState("");
    const [jdError, setJdError] = useState("");
    const inputRef = useRef(null);
    const jdInputRef = useRef(null);

    useEffect(() => {
        const loadJdStatus = async () => {
            try {
                const response = await api.get("/job-description-status");
                if (response.data.configured) {
                    setJdReady(true);
                    setActiveJdName(response.data.filename || "Active job description");
                }
            } catch {
                // The normal upload flow remains available if the API is not ready yet.
            }
        };
        loadJdStatus();
    }, []);

    const validatePdf = (nextFile, label) => {
        if (!nextFile) return false;

        if (nextFile.type !== "application/pdf" && !nextFile.name.toLowerCase().endsWith(".pdf")) {
            return `Please choose a PDF ${label}.`;
        }
        if (nextFile.size > MAX_FILE_SIZE) {
            return "That file is over 10 MB. Please choose a smaller PDF.";
        }
        return "";
    };

    const chooseFile = (nextFile) => {
        setError("");
        const validationMessage = validatePdf(nextFile, "résumé");
        if (validationMessage) {
            setError(validationMessage);
            return;
        }
        setFile(nextFile);
    };

    const chooseJdFile = (nextFile) => {
        setJdError("");
        setJdReady(false);
        const validationMessage = validatePdf(nextFile, "job description");
        if (validationMessage) {
            setJdError(validationMessage);
            return;
        }
        setJdFile(nextFile);
    };

    const uploadJobDescription = async () => {
        if (!jdFile || jdLoading) {
            if (!jdFile) setJdError("Choose a job description PDF first.");
            return;
        }

        const formData = new FormData();
        formData.append("file", jdFile);

        try {
            setJdLoading(true);
            setJdError("");
            await api.post("/upload-jd", formData, {
                headers: { "Content-Type": "multipart/form-data" },
            });
            setJdReady(true);
            setActiveJdName(jdFile.name);
        } catch (err) {
            console.error(err);
            const detail = err.response?.data?.detail;
            setJdError(
                typeof detail === "string"
                    ? detail
                    : "The job description could not be uploaded. Please try again."
            );
        } finally {
            setJdLoading(false);
        }
    };

    const uploadResume = async () => {
        if (!file || loading) {
            if (!file) setError("Choose a résumé to begin the analysis.");
            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        try {
            setLoading(true);
            setError("");
            const response = await api.post("/upload-resume", formData, {
                headers: { "Content-Type": "multipart/form-data" },
            });
            setResult(response.data);
        } catch (err) {
            console.error(err);
            const detail = err.response?.data?.detail;
            setError(
                typeof detail === "string"
                    ? detail
                    : "The analysis service is unavailable. Start the app with npm run dev and try again."
            );
        } finally {
            setLoading(false);
        }
    };

    const removeFile = (event) => {
        event.stopPropagation();
        setFile(null);
        setError("");
        if (inputRef.current) inputRef.current.value = "";
    };

    const removeJdFile = () => {
        setJdFile(null);
        setJdReady(Boolean(activeJdName));
        setJdError("");
        if (jdInputRef.current) jdInputRef.current.value = "";
    };

    return (
        <article className="upload-card">
            <div className="card-heading">
                <div>
                    <span className="mini-label">Start an analysis</span>
                    <h2>Upload candidate résumé</h2>
                </div>
                <span className="step-pill">Step 1 of 3</span>
            </div>

            <section className={`jd-upload ${jdReady ? "is-ready" : ""}`} aria-label="Job description upload">
                <div className="jd-copy">
                    <span className="jd-icon">JD</span>
                    <div>
                        <strong>Job description <em>Optional</em></strong>
                        <p>Upload it to calculate the candidate’s role match.</p>
                    </div>
                </div>

                <div className="jd-actions">
                    <input
                        ref={jdInputRef}
                        type="file"
                        accept=".pdf,application/pdf"
                        onChange={(event) => chooseJdFile(event.target.files[0])}
                        hidden
                    />
                    {jdFile ? (
                        <div className="jd-selected-file">
                            <span title={jdFile.name}>{jdFile.name}</span>
                            <button type="button" onClick={removeJdFile} aria-label="Remove job description">×</button>
                        </div>
                    ) : (
                        <button type="button" className="secondary-button" onClick={() => jdInputRef.current?.click()}>
                            Add job description
                        </button>
                    )}

                    {jdFile && !jdReady && (
                        <button type="button" className="secondary-button jd-confirm-button" onClick={uploadJobDescription} disabled={jdLoading}>
                            {jdLoading ? "Adding…" : "Use this JD"}
                        </button>
                    )}
                    {jdReady && <span className="jd-ready" title={activeJdName}><i>✓</i> JD ready</span>}
                </div>
                {jdReady && !jdFile && <p className="jd-active-note">Using: {activeJdName}</p>}
                {jdError && <p className="jd-error" role="alert">{jdError}</p>}
            </section>

            <div
                className={`drop-zone ${dragging ? "is-dragging" : ""} ${file ? "has-file" : ""}`}
                onClick={() => inputRef.current?.click()}
                onDragEnter={(event) => {
                    event.preventDefault();
                    setDragging(true);
                }}
                onDragOver={(event) => event.preventDefault()}
                onDragLeave={(event) => {
                    event.preventDefault();
                    setDragging(false);
                }}
                onDrop={(event) => {
                    event.preventDefault();
                    setDragging(false);
                    chooseFile(event.dataTransfer.files[0]);
                }}
                onKeyDown={(event) => {
                    if (event.key === "Enter" || event.key === " ") {
                        event.preventDefault();
                        inputRef.current?.click();
                    }
                }}
                role="button"
                tabIndex="0"
                aria-label="Choose or drop a PDF résumé"
            >
                <input
                    ref={inputRef}
                    type="file"
                    accept=".pdf,application/pdf"
                    onChange={(event) => chooseFile(event.target.files[0])}
                    hidden
                />

                {file ? (
                    <div className="selected-file">
                        <span className="file-icon">PDF</span>
                        <div>
                            <strong>{file.name}</strong>
                            <small>{(file.size / 1024 / 1024).toFixed(2)} MB · Ready to analyze</small>
                        </div>
                        <button type="button" onClick={removeFile} aria-label="Remove selected résumé">×</button>
                    </div>
                ) : (
                    <>
                        <div className="upload-icon"><span>↑</span></div>
                        <strong>Drop your résumé here</strong>
                        <p>or <span>browse your files</span></p>
                        <small>PDF only · Maximum 10 MB</small>
                    </>
                )}
            </div>

            {error && <p className="form-error" role="alert"><span>!</span>{error}</p>}

            <button
                type="button"
                onClick={uploadResume}
                disabled={loading}
                className="primary-button"
            >
                {loading ? (
                    <>
                        <span className="spinner" />
                        Reading candidate signals…
                    </>
                ) : (
                    <>
                        Analyze résumé
                        <span className="button-arrow">→</span>
                    </>
                )}
            </button>

            <div className="trust-note">
                <span className="shield">✓</span>
                <p><strong>Secure processing</strong><small>Your document is used only for this analysis.</small></p>
            </div>
        </article>
    );
}

export default UploadResume;
