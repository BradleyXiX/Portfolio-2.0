import { Component, StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import { CONTACT_EMAIL, mySocials } from './constants'

class RootErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false }
  }

  static getDerivedStateFromError() {
    return { hasError: true }
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="mx-auto max-w-3xl px-6 py-20 text-white">
          <h1 className="text-3xl font-bold">Bradley Chiwo</h1>
          <p className="mt-4 text-neutral-300">
            The interactive portfolio view encountered an unexpected error. You
            can reload the page or reach me directly below.
          </p>
          <div className="mt-6 flex flex-wrap items-center gap-4">
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="rounded-md bg-white/15 px-4 py-2 text-sm font-medium text-white hover:bg-white/25 cursor-pointer"
            >
              Reload page
            </button>
            <a
              href={`mailto:${CONTACT_EMAIL}`}
              className="text-sm text-sand underline underline-offset-4"
            >
              {CONTACT_EMAIL}
            </a>
            {mySocials.slice(0, 2).map((s) => (
              <a
                key={s.id}
                href={s.href}
                target="_blank"
                rel="noopener noreferrer"
                className="text-sm text-neutral-300 underline underline-offset-4 hover:text-white"
              >
                {s.name}
              </a>
            ))}
          </div>
        </main>
      )
    }
    return this.props.children
  }
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <RootErrorBoundary>
      <App />
    </RootErrorBoundary>
  </StrictMode>,
)
