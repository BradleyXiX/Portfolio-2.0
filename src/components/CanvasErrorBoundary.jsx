import { Component, Fragment } from "react";

class CanvasErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, retryCount: 0, retryKey: 0 };
    this.retryTimer = null;
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error) {
    console.error("3D Hero scene failed to load:", error);
    if (this.state.retryCount < 1 && typeof window !== "undefined") {
      this.retryTimer = window.setTimeout(() => {
        this.retryTimer = null;
        this.setState((prev) => ({
          hasError: false,
          retryCount: prev.retryCount + 1,
          retryKey: prev.retryKey + 1,
        }));
      }, 600);
    }
  }

  componentWillUnmount() {
    if (this.retryTimer != null && typeof window !== "undefined") {
      window.clearTimeout(this.retryTimer);
      this.retryTimer = null;
    }
  }

  render() {
    if (this.state.hasError) {
      return null;
    }
    return <Fragment key={this.state.retryKey}>{this.props.children}</Fragment>;
  }
}

export default CanvasErrorBoundary;
