import { useEffect } from "react";
import "./Toast.css";

const TOAST_META = {
  success: { icon: "✓", title: "Success" },
  error: { icon: "!", title: "Something went wrong" },
  info: { icon: "i", title: "Info" },
};

function Toast({ message, type = "info", onClose, duration = 3500 }) {
  const meta = TOAST_META[type] || TOAST_META.info;

  useEffect(() => {
    if (!message) return undefined;

    const timer = window.setTimeout(() => {
      onClose?.();
    }, duration);

    return () => window.clearTimeout(timer);
  }, [message, duration, onClose]);

  if (!message) return null;

  return (
    <div className="toast-container" aria-live="polite" aria-atomic="true">
      <div
        className={`toast toast-${type}`}
        role="status"
        style={{ "--toast-duration": `${duration}ms` }}
      >
        <div className="toast-icon" aria-hidden="true">
          {meta.icon}
        </div>
        <div className="toast-content">
          <strong>{meta.title}</strong>
          <span>{message}</span>
        </div>
        <button
          type="button"
          className="toast-close"
          onClick={onClose}
          aria-label="Close notification"
        >
          ×
        </button>
        <div className="toast-progress" aria-hidden="true" />
      </div>
    </div>
  );
}

export default Toast;
