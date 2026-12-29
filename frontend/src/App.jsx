import { useEffect, useRef, useState } from "react";

const MAX_FILE_SIZE = 10 * 1024 * 1024;
const ACCEPTED_TYPES = ["image/jpeg", "image/png", "image/webp"];

function LeafMark({ className = "" }) {
  return (
    <svg className={className} viewBox="0 0 36 36" fill="none" aria-hidden="true">
      <path d="M29.7 5.6C18 5.9 9.2 9.2 7.1 17.1c-1.6 6 3.1 10.6 8.6 9.1C24.1 24.2 28.9 16.4 29.7 5.6Z" fill="currentColor" />
      <path d="M7.1 30.1c4.3-7.7 9.8-12.4 17.1-17.5" stroke="white" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}

function Icon({ name, size = 22 }) {
  const shared = {
    width: size,
    height: size,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 1.7,
    strokeLinecap: "round",
    strokeLinejoin: "round",
    "aria-hidden": true,
  };
  if (name === "upload") {
    return <svg {...shared}><path d="M12 16V4m0 0L7.5 8.5M12 4l4.5 4.5" /><path d="M5 14.5v3A2.5 2.5 0 0 0 7.5 20h9a2.5 2.5 0 0 0 2.5-2.5v-3" /></svg>;
  }
  if (name === "image") {
    return <svg {...shared}><rect x="3.5" y="4" width="17" height="16" rx="2.5" /><circle cx="9" cy="9.5" r="1.5" /><path d="m5 17 4.2-4 3.1 2.7 2.3-2 4.4 3.8" /></svg>;
  }
  if (name === "spark") {
    return <svg {...shared}><path d="m12 3 1.4 5.6L19 10l-5.6 1.4L12 17l-1.4-5.6L5 10l5.6-1.4L12 3Z" /><path d="m19 15 .8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8L19 15Z" /></svg>;
  }
  if (name === "check") {
    return <svg {...shared}><path d="m5 12.5 4.3 4.2L19 7" /></svg>;
  }
  if (name === "close") {
    return <svg {...shared}><path d="m6 6 12 12M18 6 6 18" /></svg>;
  }
  return <svg {...shared}><circle cx="12" cy="12" r="9" /><path d="M12 11v5m0-8h.01" /></svg>;
}

function Field({ label, children }) {
  return (
    <div className="result-field">
      <h3>{label}</h3>
      <div>{children || <span className="muted">No information available.</span>}</div>
    </div>
  );
}

export default function App() {
  const inputRef = useRef(null);
  const cameraInputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [dragging, setDragging] = useState(false);
  const [modelState, setModelState] = useState("checking");
  const [modelMessage, setModelMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    let active = true;
    fetch("/api/identify/")
      .then(async (response) => {
        const data = await response.json();
        if (!response.ok) throw new Error(data.message || "Could not check model status.");
        return data;
      })
      .then((data) => {
        if (!active) return;
        setModelState(data.available ? "ready" : "untrained");
        setModelMessage(data.message || "");
      })
      .catch(() => {
        if (active) {
          setModelState("offline");
          setModelMessage("Start the Django API to check whether a trained model is available.");
        }
      });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!file) {
      setPreviewUrl("");
      return undefined;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function chooseFile(candidate) {
    if (!candidate) return;
    setError("");
    setResult(null);
    if (!ACCEPTED_TYPES.includes(candidate.type)) {
      setFile(null);
      setError("Choose a JPEG, PNG, or WebP image.");
      return;
    }
    if (candidate.size > MAX_FILE_SIZE) {
      setFile(null);
      setError("This image is larger than 10 MB. Choose a smaller file.");
      return;
    }
    setFile(candidate);
  }

  async function identifyPlant() {
    if (!file || modelState !== "ready" || loading) return;
    setLoading(true);
    setError("");
    setResult(null);
    const body = new FormData();
    body.append("image", file);
    try {
      const response = await fetch("/api/identify/", { method: "POST", body });
      const data = await response.json();
      if (!response.ok) {
        if (data.code === "model_not_trained") {
          setModelState("untrained");
          setModelMessage(data.message);
        }
        throw new Error(data.message || "Plant identification failed. Please try again.");
      }
      setResult(data);
    } catch (requestError) {
      setError(requestError.message || "Could not connect to the identification service.");
    } finally {
      setLoading(false);
    }
  }

  function clearImage() {
    setFile(null);
    setResult(null);
    setError("");
    if (inputRef.current) inputRef.current.value = "";
  }

  const canIdentify = Boolean(file) && modelState === "ready" && !loading;

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="Herbarium home">
          <span className="brand-mark"><LeafMark /></span>
          <span>herbarium<span className="brand-period">.</span></span>
        </a>
        <div className={`service-status ${modelState}`}>
          <span className="status-dot" />
          {modelState === "checking" && "Checking model"}
          {modelState === "ready" && "Model ready"}
          {modelState === "untrained" && "Model not trained"}
          {modelState === "offline" && "API unavailable"}
        </div>
      </header>

      <main>
        <section className="hero">
          <div className="hero-copy">
            <div className="eyebrow"><span /> PLANT KNOWLEDGE, ROOTED IN NATURE</div>
            <h1>Every leaf has<br />a <em>story</em> to tell.</h1>
            <p>Discover medicinal plants and the traditional wisdom carried through generations. Start with a photo of a leaf.</p>
            <div className="hero-note">
              <span className="note-icon"><Icon name="check" size={16} /></span>
              <span>Built to connect plant identification with traditional knowledge</span>
            </div>
          </div>
          <div className="hero-art" aria-hidden="true">
            <div className="art-glow" />
            <div className="art-orbit orbit-one" />
            <div className="art-orbit orbit-two" />
            <div className="art-stem" />
            <div className="art-leaf leaf-one" />
            <div className="art-leaf leaf-two" />
            <div className="art-leaf leaf-three" />
            <div className="art-leaf leaf-four" />
            <div className="art-leaf leaf-five" />
            <span className="art-label label-one">NATURE'S ARCHIVE</span>
            <span className="art-label label-two">01 — 10</span>
          </div>
        </section>

        <section className="workspace">
          <div className="upload-card">
            <div className="section-heading">
              <div>
                <span className="step-label">01 / IDENTIFY</span>
                <h2>Let’s meet your plant</h2>
                <p>Upload a clear photo of a single leaf to get started.</p>
              </div>
              <span className="heading-icon"><Icon name="image" size={21} /></span>
            </div>

            <input
              ref={inputRef}
              className="visually-hidden"
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={(event) => {
                chooseFile(event.target.files?.[0]);
                event.target.value = "";
              }}
            />
            <input
              ref={cameraInputRef}
              className="visually-hidden"
              type="file"
              accept="image/jpeg,image/png,image/webp"
              capture="environment"
              onChange={(event) => {
                chooseFile(event.target.files?.[0]);
                event.target.value = "";
              }}
            />

            {!file ? (
              <div
                className={`drop-zone${dragging ? " dragging" : ""}`}
                onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
                onDragLeave={() => setDragging(false)}
                onDrop={(event) => {
                  event.preventDefault();
                  setDragging(false);
                  chooseFile(event.dataTransfer.files?.[0]);
                }}
              >
                <span className="upload-icon"><Icon name="upload" size={25} /></span>
                <strong>Drop your leaf photo here</strong>
                <span className="drop-subtitle">or browse files from your device</span>
                <button className="browse-button" type="button" onClick={() => inputRef.current?.click()}>
                  Browse image
                </button>
                <button className="camera-button" type="button" onClick={() => cameraInputRef.current?.click()}>
                  Take a photo
                </button>
                <span className="file-hint">JPEG, PNG or WebP <i /> Up to 10 MB</span>
              </div>
            ) : (
              <div className="preview-frame">
                <img src={previewUrl} alt="Selected medicinal plant leaf" />
                <div className="preview-overlay">
                  <span><Icon name="image" size={15} /> {file.name}</span>
                  <button type="button" className="remove-button" onClick={clearImage} aria-label="Remove image">
                    <Icon name="close" size={17} />
                  </button>
                </div>
                <button className="change-image" type="button" onClick={() => inputRef.current?.click()}>Change image</button>
              </div>
            )}

            {error && <div className="inline-error" role="alert"><Icon name="info" size={17} />{error}</div>}
            {modelState === "untrained" && (
              <div className="model-notice" role="status">
                <Icon name="info" size={18} />
                <div><strong>Identification is not available yet</strong><span>{modelMessage || "Train the MobileNetV2 model and configure its saved weights to enable predictions."}</span></div>
              </div>
            )}
            {modelState === "offline" && <div className="model-notice" role="status"><Icon name="info" size={18} /><div><strong>Connect the backend</strong><span>{modelMessage}</span></div></div>}

            <div className="upload-actions">
              <span className="privacy-note"><Icon name="check" size={15} /> Images are processed securely</span>
              <button className="identify-button" type="button" disabled={!canIdentify} onClick={identifyPlant}>
                {loading ? <><span className="spinner" /> Identifying…</> : <>Identify plant <span aria-hidden="true">→</span></>}
              </button>
            </div>
          </div>

          <aside className="guide-card">
            <div className="guide-top">
              <span className="guide-icon"><LeafMark /></span>
              <span className="guide-kicker">A LITTLE GUIDANCE</span>
            </div>
            <h2>A clearer photo,<br />a clearer answer.</h2>
            <p>For the best results, place one leaf against a plain background in soft, natural light.</p>
            <div className="guide-divider" />
            <div className="guide-tip"><span>01</span><p>Keep the leaf in focus</p><Icon name="check" size={16} /></div>
            <div className="guide-tip"><span>02</span><p>Show the full leaf shape</p><Icon name="check" size={16} /></div>
            <div className="guide-tip"><span>03</span><p>Avoid busy backgrounds</p><Icon name="check" size={16} /></div>
            <div className="guide-footnote"><Icon name="info" size={15} />Plant information is educational, not medical advice.</div>
          </aside>
        </section>

        {result && (
          <section className="result-card" aria-live="polite">
            <div className="result-heading">
              <div><span className="step-label">02 / DISCOVER</span><h2>Your plant results</h2></div>
              <span className={`result-badge ${result.status}`}>
                {result.status === "identified" ? "IDENTIFIED" : result.status === "low_confidence" ? "LOW CONFIDENCE" : "INFORMATION UNAVAILABLE"}
              </span>
            </div>
            <div className="result-content">
              <div className="result-image"><img src={previewUrl} alt="Uploaded plant leaf" /></div>
              <div className="result-details">
                {result.status === "identified" && result.plant ? (
                  <>
                    <div className="plant-title">
                      <div><h2>{result.plant.name}</h2><p>{result.plant.scientific_name || "Scientific name not provided"}</p></div>
                      <span className="confidence"><strong>{(result.confidence * 100).toFixed(1)}%</strong><span>confidence</span></span>
                    </div>
                    <Field label="Common names">{result.plant.common_names?.length ? result.plant.common_names.join(", ") : null}</Field>
                    <Field label="About this plant">{result.plant.description}</Field>
                    <Field label="Medicinal uses">{result.plant.medicinal_uses}</Field>
                    <Field label="Traditional applications">{result.plant.traditional_applications}</Field>
                    <Field label="Additional information">{result.plant.additional_information}</Field>
                  </>
                ) : (
                  <div className="result-message">
                    <span className="result-message-icon"><Icon name="info" size={22} /></span>
                    <h2>{result.status === "low_confidence" ? "We couldn’t identify this plant reliably." : "Plant information isn’t in the database yet."}</h2>
                    <p>{result.message}</p>
                    {result.predicted_label && (
                      <p className="confidence-line">
                        Predicted label: <strong>{result.predicted_label}</strong>
                        {typeof result.confidence === "number" && <> · Confidence: {(result.confidence * 100).toFixed(1)}%</>}
                      </p>
                    )}
                  </div>
                )}
              </div>
            </div>
          </section>
        )}
      </main>

      <footer className="footer">
        <a className="brand footer-brand" href="#"><span className="brand-mark"><LeafMark /></span><span>herbarium<span className="brand-period">.</span></span></a>
        <span>Preserving plant knowledge, one leaf at a time.</span>
        <span className="footer-mark">GROW WITH CARE <LeafMark /></span>
      </footer>
    </div>
  );
}
