import API_BASE_URL from "../config";
// import { useState, useRef } from "react";
// import './imagestego.css'

// function EmbedPage() {
//   const fileRef = useRef(null);

//   const [selectedFile, setSelectedFile] = useState(null);
//   const [preview, setPreview] = useState("");
//   const [message, setMessage] = useState("");
//   const [password, setPassword] = useState("");
//   const [loading, setLoading] = useState(false);
//   const [error, setError] = useState("");
//   const [resultUrl, setResultUrl] = useState("");

//   const handleFileChange = (e) => {
//     const file = e.target.files[0];

//     if (!file) return;

//     setSelectedFile(file);
//     setPreview(URL.createObjectURL(file));
//     setError("");
//   };

//   const handleDrop = (e) => {
//     e.preventDefault();

//     const file = e.dataTransfer.files[0];

//     if (!file) return;

//     setSelectedFile(file);
//     setPreview(URL.createObjectURL(file));
//     setError("");
//   };

//   const handleEmbed = async () => {
//     if (!selectedFile) {
//       setError("Please select an image.");
//       return;
//     }

//     if (!message.trim()) {
//       setError("Please enter a secret message.");
//       return;
//     }

//     setLoading(true);
//     setError("");

  
//   try{
//     const formData=new FormData();
//     formData.append("image",selectedFile)
//     formData.append("message",message);
//     formData.append("password",password);
//     const response =await fetch(`${API_BASE_URL}/imageembed`,{
//       method:"POST",
//       body:formData,
//     });
    
//     if (!response.ok) {
//       throw new Error("Embedding failed");
//     }
//     const blob =await response.blob();
//     const url =URL.createObjectURL(blob)
//     setResultUrl(url)

//   }
//   catch (err) {

//     setError(err.message);

//   } finally {

//     setLoading(false);

//   }
//   };
//   return (
//     <div className="embed-page">
//       <h2>Embed Image</h2>

//       <div
//         className="drop-zone"
//         onDragOver={(e) => e.preventDefault()}
//         onDrop={handleDrop}
//       >
//         {preview ? (
//           <img src={preview} alt="Preview" className="preview-img" />
//         ) : (
//           <p>Drop image here or click Browse</p>
//         )}

//         <button
//           type="button"
//           onClick={() => fileRef.current.click()}
//         >
//           Browse Image
//         </button>

//         <input
//           type="file"
//           accept=".png,.bmp,.jpg,.jpeg,image/png,image/bmp,image/jpeg"
//           hidden
//           ref={fileRef}
//           onChange={handleFileChange}
//         />
//       </div>

//       <div className="msg-box">
//         <label>Secret Message</label>

//         <textarea
//           rows={4}
//           placeholder="Enter your secret message"
//           value={message}
//           onChange={(e) => setMessage(e.target.value)}
//         />
//       </div>

//       <div className="password-field">
//         <label>Password</label>

//         <input
//           type="password"
//           placeholder="Enter password"
//           value={password}
//           onChange={(e) => setPassword(e.target.value)}
//         />
//       </div>

//       {error && <p className="error-text">{error}</p>}

//       <div className="embed-btn">
//         <button
//           onClick={handleEmbed}
//           disabled={loading}
//         >
//           {loading ? "Embedding..." : "Embed"}
//         </button>
//       </div>

//       {resultUrl && (
//         <div className="result-box">
//           <p>Stego image created successfully!</p>

//           <a href={resultUrl} download="stego_image.png">
//             Download Image
//           </a>
//         </div>
//       )}
//     </div>
//   );
// }

// export default EmbedPage;
import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import './imagestego.css'
import eyeopen from "../assets/eye-open.png";
import eyeclose from "../assets/eye-close.png";

function EmbedPage() {
  const fileRef = useRef(null);
  const navigate = useNavigate();
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState("");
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
    setPreview(URL.createObjectURL(file));
    setError("");
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (!file) return;
    setSelectedFile(file);
    setPreview(URL.createObjectURL(file));
    setError("");
  };

  const handleEmbed = async () => {
    if (!selectedFile) {
      setError("Please select an image.");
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
      formData.append("image", selectedFile);
      formData.append("message", message);
      formData.append("password", password);
      formData.append("user_id", localStorage.getItem("user_id") || "");
      const response = await fetch(`${API_BASE_URL}/imageembed`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Embedding failed");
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
    <div className="embed-page">
      <button
        type="button"
        className="back-btn"
        onClick={() => navigate(-1)}
      >
        ← Back
      </button>
      <h2>Embed Image</h2>
      <div
        className="drop-zone"
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
      >
        {preview ? (
          <img src={preview} alt="Preview" className="preview-img" />
        ) : (
          <p>Drop image here or click Browse</p>
        )}
        <button
          type="button"
          onClick={() => fileRef.current.click()}
        >
          Browse Image
        </button>
        <input
          type="file"
          accept=".png,.bmp,.jpg,.jpeg,image/png,image/bmp,image/jpeg"
          hidden
          ref={fileRef}
          onChange={handleFileChange}
        />
      </div>
      <div className="msg-box">
        <label>Secret Message</label>
        <textarea
          rows={4}
          placeholder="Enter your secret message"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
        />
      </div>
      <div className="password-field">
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
      {error && <p className="error-text">{error}</p>}
      <div className="embed-btn">
        <button
          onClick={handleEmbed}
          disabled={loading}
        >
          {loading ? "Embedding..." : "Embed"}
        </button>
      </div>
      {resultUrl && (
        <div className="result-box">
          <p>Stego image created successfully!</p>
          <a href={resultUrl} download="stego_image.png">
            Download Image
          </a>
        </div>
      )}
    </div>
  );
}

export default EmbedPage;