import { Component, StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App.jsx";

const CHUNK_RELOAD_KEY = "portfolio_chunk_reload";

if (typeof window !== "undefined") {
  window.addEventListener("vite:preloadError", () => {
    try {
      if (!window.sessionStorage.getItem(CHUNK_RELOAD_KEY)) {
        window.sessionStorage.setItem(CHUNK_RELOAD_KEY, "1");
        window.location.reload();
      }
    } catch {
      window.location.reload();
    }
  });
}

class RootErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error) {
    console.error("Application render failed:", error);
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="min-h-screen flex flex-col items-center justify-center px-6 text-center bg-primary text-white">
          <h1 className="text-2xl font-bold mb-2">Something went wrong loading this page</h1>
          <p className="text-neutral-400 text-sm mb-5 max-w-md">
            Please reload to fetch the latest version of the portfolio.
          </p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="px-5 py-2.5 rounded-md bg-sand text-primary font-semibold text-sm cursor-pointer"
          >
            Reload page
          </button>
        </main>
      );
    }
    return this.props.children;
  }
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <RootErrorBoundary>
      <App />
    </RootErrorBoundary>
  </StrictMode>
);
