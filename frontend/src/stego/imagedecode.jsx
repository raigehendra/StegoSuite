import API_BASE_URL from "../config";
// import { useRef, useState } from "react";
// import './imagedecode.css'

// function ImgDecode() {
//   const fileInputRef = useRef(null);
//   const [fileSelected, setFileSelected] = useState(null);
//   const [pass, setPass] = useState("");
//   const [loading, setLoading] = useState(false);
//   const [error, setError] = useState("");
//   const [secretMsg, setSecretMsg] = useState("");

//   const handleChange = (e) => {
//     setFileSelected(e.target.files[0]);
//     setSecretMsg("");
//     setError("");
//   };

//   const handleUploadClick = () => {
//     fileInputRef.current.click();
//   };

//   const handleDecode = async () => {
//     if (!fileSelected) {
//       setError("Please select a stego image.");
//       return;
//     }

//     setLoading(true);
//     setError("");
//     setSecretMsg("");

//     try {
//       const formData = new FormData();
//       formData.append("image", fileSelected);
//       formData.append("password", pass);

//       const response = await fetch(`${API_BASE_URL}/imagedecode`, {
//         method: "POST",
//         body: formData,
//       });

//       const data = await response.json();

//       if (!response.ok) {
//         throw new Error(data.error || "Decoding failed");
//       }

//       setSecretMsg(data.message);
//     } catch (err) {
//       setError(err.message);
//     } finally {
//       setLoading(false);
//     }
//   };

//   return (
//     <div className="decode">
//       <div className="stegoimg" onClick={handleUploadClick}>
//         <input
//           type="file"
//           accept=".png,.bmp,image/png,image/bmp"
//           hidden
//           ref={fileInputRef}
//           onChange={handleChange}
//         />
//         {fileSelected ? (
//           <p>{fileSelected.name}</p>
//         ) : (
//           <p>Click to upload stego image (PNG/BMP only)</p>
//         )}
//       </div>

//       <div className="password">
//         <label>Password</label>
//         <input
//           type="password"
//           placeholder="Enter password"
//           value={pass}
//           onChange={(e) => setPass(e.target.value)}
//         />
//       </div>

//       {error && <p className="error-text">{error}</p>}

//       <button type="button" onClick={handleDecode} disabled={loading}>
//         {loading ? "Decoding..." : "Decode"}
//       </button>

//       {secretMsg && (
//         <div className="result-box">
//           <p>Hidden message:</p>
//           <p className="secret-message">{secretMsg}</p>
//         </div>
//       )}
//     </div>
//   );
// }

// export default ImgDecode;
import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import MetricCard from "../evaluation/MetricCard";
import './imagedecode.css'
import eyeopen from "../assets/eye-open.png";
import eyeclose from "../assets/eye-close.png";

function ImgDecode() {
  const fileInputRef = useRef(null);
  const navigate = useNavigate();
  const [fileSelected, setFileSelected] = useState(null);
  const [pass, setPass] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [secretMsg, setSecretMsg] = useState("");
  const [qualityEval, setQualityEval] = useState(null);

  const handleChange = (e) => {
    setFileSelected(e.target.files[0]);
    setSecretMsg("");
    setError("");
    setQualityEval(null);
  };

  const handleUploadClick = () => {
    fileInputRef.current.click();
  };

  const handleDecode = async () => {
    if (!fileSelected) {
      setError("Please select a stego image.");
      return;
    }

    setLoading(true);
    setError("");
    setSecretMsg("");
    setQualityEval(null);

    try {
      const formData = new FormData();
      formData.append("image", fileSelected);
      formData.append("password", pass);
      formData.append("user_id", localStorage.getItem("user_id") || "");

      const response = await fetch(`${API_BASE_URL}/imagedecode`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Decoding failed");
      }

      setSecretMsg(data.message);
      // Show the quality evaluation calculated by the backend during decoding.
      setQualityEval(data.quality_evaluation || null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="decode">
      <button
        type="button"
        className="back-btn"
        onClick={() => navigate(-1)}
      >
        ← Back
      </button>

      <h2>Decode Image</h2>

      <div className="stegoimg" onClick={handleUploadClick}>
        <input
          type="file"
          accept=".png,.bmp,image/png,image/bmp"
          hidden
          ref={fileInputRef}
          onChange={handleChange}
        />
        {fileSelected ? (
          <p>{fileSelected.name}</p>
        ) : (
          <p>Click to upload stego image (PNG/BMP only)</p>
        )}
      </div>

      <div className="password">
        <label>Password</label>
        <div className="password-input-wrapper">
          <input
            type={showPassword ? "text" : "password"}
            placeholder="Enter password"
            value={pass}
            onChange={(e) => setPass(e.target.value)}
          />
          <img
            src={showPassword ? eyeopen : eyeclose}
            alt={showPassword ? "Hide password" : "Show password"}
            className="eye-icon"
            onClick={() => setShowPassword((prev) => !prev)}
          />
        </div>
      </div>

      {error && <p className="error-text">{error}</p>}

      <button type="button" onClick={handleDecode} disabled={loading}>
        {loading ? "Decoding..." : "Decode"}
      </button>

      {secretMsg && (
        <div className="result-box">
          <p>Hidden message:</p>
          <p className="secret-message">{secretMsg}</p>
        </div>
      )}
      {qualityEval && (
        <MetricCard title="Image Quality (auto-compared)" metrics={qualityEval} />
      )}
    </div>
  );
}

export default ImgDecode;