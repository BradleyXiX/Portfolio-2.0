import { useEffect, useRef, useState } from "react";
import { CONTACT_EMAIL } from "../constants";

const CopyEmailButton = ({
  email = CONTACT_EMAIL,
  idleLabel = "Copy email",
  copiedLabel = "Email copied",
  errorMessage = "Couldn’t copy. Select the address below.",
  className = "",
  statusClassName = "",
}) => {
  const [status, setStatus] = useState("idle"); // "idle" | "copied" | "error"
  const isMountedRef = useRef(true);
  const requestIdRef = useRef(0);
  const timerRef = useRef(null);

  useEffect(() => {
    isMountedRef.current = true;
    return () => {
      isMountedRef.current = false;
      if (timerRef.current !== null) {
        window.clearTimeout(timerRef.current);
        timerRef.current = null;
      }
    };
  }, []);

  const clearResetTimer = () => {
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
  };

  const handleCopy = async () => {
    const reqId = ++requestIdRef.current;
    clearResetTimer();

    if (
      typeof navigator === "undefined" ||
      !navigator.clipboard ||
      typeof navigator.clipboard.writeText !== "function"
    ) {
      setStatus("error");
      return;
    }

    try {
      await navigator.clipboard.writeText(email);
      if (!isMountedRef.current || requestIdRef.current !== reqId) {
        return;
      }
      setStatus("copied");
      timerRef.current = window.setTimeout(() => {
        if (isMountedRef.current && requestIdRef.current === reqId) {
          setStatus("idle");
        }
      }, 2500);
    } catch {
      if (!isMountedRef.current || requestIdRef.current !== reqId) {
        return;
      }
      setStatus("error");
    }
  };

  const isCopied = status === "copied";
  const isError = status === "error";

  return (
    <span className="about-copy-wrap">
      <button
        type="button"
        onClick={handleCopy}
        className={
          className ||
          "relative px-4 py-3 text-sm text-center rounded-lg bg-primary cursor-pointer"
        }
        data-copy-status={status}
      >
        <span className="about-copy-btn-inner">
          <img
            src={isCopied ? "/assets/copy-done.svg" : "/assets/copy.svg"}
            className="w-4 h-4 shrink-0"
            alt=""
            aria-hidden="true"
          />
          <span className="about-copy-label">
            {isCopied ? copiedLabel : idleLabel}
          </span>
        </span>
      </button>
      <span
        role="status"
        aria-live="polite"
        aria-atomic="true"
        className={
          isError
            ? statusClassName || "about-copy-status about-copy-status-error"
            : "sr-only"
        }
      >
        {isCopied ? copiedLabel : isError ? errorMessage : ""}
      </span>
    </span>
  );
};

export default CopyEmailButton;
