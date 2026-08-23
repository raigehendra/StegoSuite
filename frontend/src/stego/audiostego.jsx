import API_BASE_URL from "../config";
// import { useState, useRef } from "react";
// import './audiostego.css'
// function EmbedAudio() {
//   const fileRef = useRef(null);

//   const [selectedFile, setSelectedFile] = useState(null);
//   const [message, setMessage] = useState("");
//   const [password, setPassword] = useState("");
//   const [loading, setLoading] = useState(false);
//   const [error, setError] = useState("");
//   const [resultUrl, setResultUrl] = useState("");

//   const handleFileChange = (e) => {
//     const file = e.target.files[0];

//     if (!file) return;

//     setSelectedFile(file);
//     setError("");
//   };

//   const handleDrop = (e) => {
//     e.preventDefault();

//     const file = e.dataTransfer.files[0];

//     if (!file) return;

//     setSelectedFile(file);
//     setError("");
//   };

//   const handleEmbed = async () => {
//     if (!selectedFile) {
//       setError("Please select an audio file.");
//       return;
//     }

//     if (!message.trim()) {
//       setError("Please enter a secret message.");
//       return;
//     }

//     setLoading(true);
//     setError("");

//     try {
//       const formData = new FormData();
//       formData.append("audio", selectedFile);
//       formData.append("message", message);
//       formData.append("password", password);

//       const response = await fetch(`${API_BASE_URL}/audioembed`, {
//         method: "POST",
//         body: formData,
//       });

//       if (!response.ok) {
//         const data = await response.json().catch(() => ({}));
//         throw new Error(data.error || "Embedding failed.");
//       }

//       const blob = await response.blob();
//       const url = URL.createObjectURL(blob);

//       setResultUrl(url);
//     } catch (err) {
//       setError(err.message);
//     } finally {
//       setLoading(false);
//     }
//   };

//   return (
//     <div className="embed-audio-page">
//       <h2>Embed Audio</h2>

//       <div
//         className="audio-drop-zone"
//         onDragOver={(e) => e.preventDefault()}
//         onDrop={handleDrop}
//       >
//         <p>
//           {selectedFile
//             ? selectedFile.name
//             : "Drop audio file here or click Browse"}
//         </p>

//         <button
//           type="button"
//           onClick={() => fileRef.current.click()}
//         >
//           Browse Audio
//         </button>

//         <input
//           type="file"
//           accept=".wav"
//           hidden
//           ref={fileRef}
//           onChange={handleFileChange}
//         />
//       </div>

//       <div className="audio-message-box">
//         <label>Secret Message</label>

//         <textarea
//           rows={4}
//           placeholder="Enter secret message"
//           value={message}
//           onChange={(e) => setMessage(e.target.value)}
//         />
//       </div>

//       <div className="audio-password-field">
//         <label>Password</label>

//         <input
//           type="password"
//           placeholder="Enter password"
//           value={password}
//           onChange={(e) => setPassword(e.target.value)}
//         />
//       </div>

//       {error && <p className="audio-error-text">{error}</p>}

//       <div className="audio-embed-btn">
//         <button onClick={handleEmbed} disabled={loading}>
//           {loading ? "Embedding..." : "Embed"}
//         </button>
//       </div>

//       {resultUrl && (
//         <div className="audio-result-box">
//           <p>Stego audio created successfully!</p>

//           <a href={resultUrl} download="stego_audio.wav">
//             Download Audio
//           </a>
//         </div>
//       )}
//     </div>
//   );
// }

// export default EmbedAudio;
import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import './audiostego.css'
import eyeopen from "../assets/eye-open.png";
import eyeclose from "../assets/eye-close.png";

function EmbedAudio() {
  const fileRef = useRef(null);
  const navigate = useNavigate();

  const [selectedFile, setSelectedFile] = useState(null);
  const [message, setMessage] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [resultUrl, setResultUrl] = useState("");

  const handleFileChange = (e) => {
    const file = e.target.files[0];

    if (!file) return;

    setSelectedFile(file);
    setError("");
  };

  const handleDrop = (e) => {
    e.preventDefault();

    const file = e.dataTransfer.files[0];

    if (!file) return;

    setSelectedFile(file);
    setError("");
  };

  const handleEmbed = async () => {
    if (!selectedFile) {
      setError("Please select an audio file.");
      return;
    }

    if (!message.trim()) {
      setError("Please enter a secret message.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("audio", selectedFile);
      formData.append("message", message);
      formData.append("password", password);
      formData.append("user_id", localStorage.getItem("user_id") || "");

      const response = await fetch(`${API_BASE_URL}/audioembed`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.error || "Embedding failed.");
      }

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);

      setResultUrl(url);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="embed-audio-page">
      <button
        type="button"
        className="back-btn"
        onClick={() => navigate(-1)}
      >
        ← Back
      </button>

      <h2>Embed Audio</h2>

      <div
        className="audio-drop-zone"
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
      >
        <p>
          {selectedFile
            ? selectedFile.name
            : "Drop audio file here or click Browse"}
        </p>

        <button
          type="button"
          onClick={() => fileRef.current.click()}
        >
          Browse Audio
        </button>

        <input
          type="file"
          accept=".wav"
          hidden
          ref={fileRef}
          onChange={handleFileChange}
        />
      </div>

      <div className="audio-message-box">
        <label>Secret Message</label>

        <textarea
          rows={4}
          placeholder="Enter secret message"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
        />
      </div>

      <div className="audio-password-field">
        <label>Password</label>

        <div className="password-input-wrapper">
          <input
            type={showPassword ? "text" : "password"}
            placeholder="Enter password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <img
            src={showPassword ? eyeopen : eyeclose}
            alt={showPassword ? "Hide password" : "Show password"}
            className="eye-icon"
            onClick={() => setShowPassword((prev) => !prev)}
          />
        </div>
      </div>

      {error && <p className="audio-error-text">{error}</p>}

      <div className="audio-embed-btn">
        <button onClick={handleEmbed} disabled={loading}>
          {loading ? "Embedding..." : "Embed"}
        </button>
      </div>

      {resultUrl && (
        <div className="audio-result-box">
          <p>Stego audio created successfully!</p>

          <a href={resultUrl} download="stego_audio.wav">
            Download Audio
          </a>
        </div>
      )}
    </div>
  );
}

export default EmbedAudio;
