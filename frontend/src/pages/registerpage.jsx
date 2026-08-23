import API_BASE_URL from "../config";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import eyeopen from "../assets/eye-open.png";
import eyeclose from "../assets/eye-close.png";
import aivideo from "../assets/background.mp4";
import googleIcon from "../assets/google-icon.png";
import facebookIcon from "../assets/facebook-icon.png";
import Toast from "../components/Toast";
import "./registerpage.css";

function Registers() {
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [sPassword, setSPassword] = useState(false);
  const [sConfirmPassword, setSConfirmPassword] = useState(false);
  const [toast, setToast] = useState(null);

  const showToast = (message, type = "info", duration = 3500) => {
    setToast({ message, type, duration });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!name.trim()) {
      showToast("Name is required", "error");
      return;
    }

    if (!email.endsWith("@gmail.com")) {
      showToast("Email must be @gmail.com", "error");
      return;
    }

    if (password.length < 6) {
      showToast("Password must be at least 6 characters", "error");
      return;
    }

    if (password !== confirmPassword) {
      showToast("Passwords do not match", "error");
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/signup`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          username: name,
          email,
          password,
        }),
      });

      const data = await response.json();

      if (response.ok && data.message === "User registered successfully") {
        showToast(data.message, "success", 1200);
        window.setTimeout(() => navigate("/"), 900);
      } else {
        showToast(data.message || "Unable to register", "error");
      }
    } catch (error) {
      console.log(error);
      showToast("Server Error", "error");
    }
  };

  return (
    <div className="signuppage">
      <video className="bg-video" autoPlay muted loop playsInline>
        <source src={aivideo} type="video/mp4" />
      </video>
      <div className="overlay" />

      <Toast
        message={toast?.message}
        type={toast?.type}
        duration={toast?.duration}
        onClose={() => setToast(null)}
      />

      <div className="card1">
        <div className="card1-header">
          <p>Create your account</p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="field">
            <label>Name</label>
            <input
              type="text"
              placeholder="Enter your name"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>

          <div className="field">
            <label>Email</label>
            <input
              type="email"
              placeholder="you@gmail.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="field">
            <label>Password</label>
            <div className="password">
              <input
                className="password-input"
                type={sPassword ? "text" : "password"}
                placeholder="Minimum 6 characters"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
              <img
                className="eye-icon"
                src={sPassword ? eyeopen : eyeclose}
                alt="Show password"
                onClick={() => setSPassword(!sPassword)}
              />
            </div>
          </div>

          <div className="field">
            <label>Confirm Password</label>
            <div className="password">
              <input
                className="password-input"
                type={sConfirmPassword ? "text" : "password"}
                placeholder="Re-enter password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
              />
              <img
                className="eye-icon"
                src={sConfirmPassword ? eyeopen : eyeclose}
                alt="Show password"
                onClick={() => setSConfirmPassword(!sConfirmPassword)}
              />
            </div>
          </div>

          <button className="btn-submit" type="submit">
            Register
          </button>
        </form>

        <div className="divider">
          <span>or continue with</span>
        </div>

        <div className="social-login">
          <button
            type="button"
            className="social-btn"
            onClick={() => showToast("Google login coming soon", "info")}
          >
            <img className="social-icon" src={googleIcon} alt="Google" />
            Google
          </button>
          <button
            type="button"
            className="social-btn"
            onClick={() => showToast("Facebook login coming soon", "info")}
          >
            <img className="social-icon" src={facebookIcon} alt="Facebook" />
            Facebook
          </button>
        </div>
      </div>
    </div>
  );
}

export default Registers;
