import API_BASE_URL from "../config";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./loginpage.css";
import aivideo from "../assets/background.mp4";
import eyeopen from "../assets/eye-open.png";
import eyeclose from "../assets/eye-close.png";
import googleIcon from "../assets/google-icon.png";
import facebookIcon from "../assets/facebook-icon.png";
import Toast from "../components/Toast";

function Login() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [toast, setToast] = useState(null);

  const showToast = (message, type = "info", duration = 3500) => {
    setToast({ message, type, duration });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!email.endsWith("@gmail.com")) {
      showToast("Email must end with @gmail.com", "error");
      return;
    }

    if (password.length < 6) {
      showToast("Password must be at least 6 characters", "error");
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (response.ok && data.message === "Login successful") {
        localStorage.setItem("token", data.user_id);
        localStorage.setItem("user_id", data.user_id);
        localStorage.setItem("username", data.username || "");
        localStorage.setItem("email", data.email || email);

        showToast(data.message, "success", 1200);
        window.setTimeout(() => navigate("/homepage"), 900);
      } else {
        showToast(data.message || "Unable to log in", "error");
      }
    } catch (err) {
      console.log(err);
      showToast("Server Error", "error");
    }
  };

  return (
    <div className="page">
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

      <div className="card">
        <div className="card-header">
          <h1 className="title">StegoSuite</h1>
          <p className="subtitle">Secure multimedia stegannography workbench</p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="field">
            <label className="label">Email</label>
            <input
              className="input"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="hello@gmail.com"
            />
          </div>

          <div className="field">
            <label className="label">Password</label>
            <div className="password-wrapper">
              <input
                className="input password-input"
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="******"
              />
              <img
                className="eye-icon"
                src={showPassword ? eyeopen : eyeclose}
                alt="Toggle password visibility"
                onClick={() => setShowPassword(!showPassword)}
              />
            </div>
          </div>

          <button className="btn-submit" type="submit">
            Login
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

        <p className="footer-text">
          Don't have an account?
          <span className="link" onClick={() => navigate("/signup")}>
            Register
          </span>
        </p>
      </div>
    </div>
  );
}

export default Login;
