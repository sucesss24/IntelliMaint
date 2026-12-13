
import { useState } from "react";
import API from "../services/api";
import {
  Gauge,
  Lock,
  Mail,
  Eye,
  EyeOff,
  ShieldCheck,
  Activity,
  UserRound,
  UserPlus,
} from "lucide-react";

import "./Login.css";

function Login({ onLogin }) {
  const [isRegister, setIsRegister] = useState(false);

  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  const switchMode = (registerMode) => {
    setIsRegister(registerMode);
    setError("");
    setSuccess("");
    setPassword("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setError("");
    setSuccess("");
    setLoading(true);

    try {
      if (isRegister) {
        const response = await API.post("/api/auth/register", {
          username: username.trim(),
          email: email.trim().toLowerCase(),
          password,
        });

        setSuccess(
          response.data.message ||
          "Registration successful. Awaiting Admin approval."
        );

        setIsRegister(false);
        setPassword("");
      } else {
        const response = await API.post("/api/auth/login", {
          email: email.trim().toLowerCase(),
          password,
        });

        localStorage.setItem("token", response.data.access_token);
        onLogin();
      }
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-wrapper">

        {/* LEFT BRAND PANEL */}
        <section className="login-brand-panel">

          <div className="login-brand">
            <div className="login-brand-icon">
              <Gauge size={28} />
            </div>

            <div>
              <h2>IntelliMaint</h2>
              <span>ASSET INTELLIGENCE</span>
            </div>
          </div>

          <div className="login-brand-content">

            <span className="login-tag">
              <Activity size={15} />
              AI-POWERED MONITORING
            </span>

            <h1>
              Predict failures.
              <br />
              <span>Prevent downtime.</span>
            </h1>

            <p className="login-description">
              Monitor asset health, identify potential equipment
              failures, and manage maintenance operations through
              one intelligent platform.
            </p>

            <div className="login-features">

              <div className="login-feature">
                <div className="login-feature-icon">
                  <Activity size={20} />
                </div>

                <div>
                  <strong>Intelligent Predictions</strong>
                  <span>
                    AI-powered equipment health analysis
                  </span>
                </div>
              </div>

              <div className="login-feature">
                <div className="login-feature-icon">
                  <ShieldCheck size={20} />
                </div>

                <div>
                  <strong>Proactive Maintenance</strong>
                  <span>
                    Identify risks before failures occur
                  </span>
                </div>
              </div>

            </div>
          </div>

          <div className="login-brand-footer">
            <span>ASSET INTELLIGENCE PLATFORM</span>
            <span>© 2026 IntelliMaint</span>
          </div>

        </section>

        {/* RIGHT AUTHENTICATION PANEL */}
        <section className="login-form-panel">

          <div className="login-form-content">

            <div className="login-mobile-logo">
              <Gauge size={25} />
              <strong>IntelliMaint</strong>
            </div>

            <div className="login-heading">

              <span className="login-welcome">
                {isRegister ? "JOIN INTELLIMAINT" : "WELCOME BACK"}
              </span>

              <h2>
                {isRegister
                  ? "Create your account"
                  : "Sign in to your account"}
              </h2>

              <p>
                {isRegister
                  ? "Register as a technician to request platform access."
                  : "Enter your credentials to access your workspace."}
              </p>

            </div>

            <form className="login-card" onSubmit={handleSubmit}>

              {isRegister && (
                <div className="login-field">
                  <label htmlFor="register-username">
                    Username
                  </label>

                  <div className="login-input">
                    <UserRound size={18} />

                    <input
                      id="register-username"
                      type="text"
                      placeholder="Enter your username"
                      value={username}
                      onChange={(e) => setUsername(e.target.value)}
                      minLength={3}
                      maxLength={100}
                      autoComplete="username"
                      required
                    />
                  </div>
                </div>
              )}

              <div className="login-field">
                <label htmlFor="login-email">
                  Email Address
                </label>

                <div className="login-input">
                  <Mail size={18} />

                  <input
                    id="login-email"
                    type="email"
                    placeholder="Enter your email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    autoComplete="email"
                    required
                  />
                </div>
              </div>

              <div className="login-field">
                <label htmlFor="login-password">
                  Password
                </label>

                <div className="login-input">
                  <Lock size={18} />

                  <input
                    id="login-password"
                    type={showPassword ? "text" : "password"}
                    placeholder={
                      isRegister
                        ? "Create a password (minimum 8 characters)"
                        : "Enter your password"
                    }
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    minLength={isRegister ? 8 : undefined}
                    maxLength={128}
                    autoComplete={
                      isRegister ? "new-password" : "current-password"
                    }
                    required
                  />

                  <button
                    type="button"
                    className="password-toggle"
                    onClick={() => setShowPassword(!showPassword)}
                    aria-label={
                      showPassword ? "Hide password" : "Show password"
                    }
                  >
                    {showPassword
                      ? <EyeOff size={18} />
                      : <Eye size={18} />}
                  </button>
                </div>
              </div>

              {error && (
                <p className="login-form-error" role="alert">
                  {error}
                </p>
              )}

              {success && (
                <p className="login-form-success" role="status">
                  <ShieldCheck size={17} />
                  {success}
                </p>
              )}

              {isRegister && (
                <p className="login-approval-note">
                  <ShieldCheck size={16} />
                  Your account will remain pending until an Admin approves it.
                </p>
              )}

              <button
                type="submit"
                className="login-button"
                disabled={loading}
              >
                {loading
                  ? (isRegister ? "Creating account..." : "Signing in...")
                  : (isRegister ? "Create Account" : "Sign In")}
              </button>

            </form>

            <div className="login-switch">
              {isRegister
                ? "Already have an account?"
                : "Don't have an account?"}

              <button
                type="button"
                onClick={() => switchMode(!isRegister)}
              >
                {isRegister ? "Sign In" : "Register"}
              </button>
            </div>

            <div className="login-security">
              <ShieldCheck size={17} />
              <span>
                Secure authentication protected by IntelliMaint
              </span>
            </div>

          </div>

        </section>

      </div>
    </div>
  );
}

export default Login;
