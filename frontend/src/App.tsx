
import { useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:8000'

type Analysis = {
  valid: boolean
  score: number
  strength: string
  length: number
  entropy_bits: number
  composition: {
    lowercase: boolean
    uppercase: boolean
    digits: boolean
    symbols: boolean
    unique_characters: number
  }
  patterns: string[]
  feedback: {
    guesses_log10: number
    warning: string
    suggestions: string[]
  } | null
  recommendations: string[]
}

function App() {
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [error, setError] = useState('')

  const [length, setLength] = useState(16)
  const [generatedPassword, setGeneratedPassword] = useState('')
  const [generating, setGenerating] = useState(false)
  const [copied, setCopied] = useState(false)

  async function handleAnalyze() {
    if (!password) {
      setError('Enter a password to begin analysis.')
      return
    }

    setAnalyzing(true)
    setError('')
    setAnalysis(null)

    try {
      const response = await fetch(`${API}/api/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ password }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Analysis failed.')
      }

      setAnalysis(data)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to connect to CipherGauge API.',
      )
    } finally {
      setAnalyzing(false)
    }
  }

  async function handleGenerate() {
    setGenerating(true)
    setGeneratedPassword('')
    setCopied(false)

    try {
      const response = await fetch(
        `${API}/api/generate`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ length }),
          cache: 'no-store',
        },
      )
      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Generation failed.')
      }

      setGeneratedPassword(data.password)
    } catch {
      setError('Unable to generate a password. Check the backend connection.')
    } finally {
      setGenerating(false)
    }
  }

  async function handleCopy() {
    if (!generatedPassword) return

    try {
      await navigator.clipboard.writeText(generatedPassword)
      setCopied(true)
    } catch {
      setError('Clipboard access was blocked by your browser.')
    }
  }

  const strengthClass = analysis
    ? ['very-weak', 'weak', 'fair', 'strong', 'very-strong'][analysis.score]
    : ''

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="/">
          <span className="brand-mark">C</span>
          <span>CIPHER<span className="brand-light">GAUGE</span></span>
        </a>

        <div className="topbar-right">
          <span className="status-dot" />
          <span className="system-status">ENGINE ONLINE</span>
          <span className="version">V1.0</span>
        </div>
      </header>

      <section className="intro">
        <div className="eyebrow">
          <span className="eyebrow-line" />
          PASSWORD INTELLIGENCE PLATFORM
        </div>
        <h1>Know your password's<br /><span>strength.</span></h1>
        <p className="intro-copy">
          Analyze password security, identify vulnerabilities and
          generate stronger credentials.
        </p>
      </section>

      <section className="workspace">
        <div className="section-heading">
          <div>
            <span className="section-index">01 / ANALYSIS</span>
            <h2>Password analyzer</h2>
          </div>
          <span className="live-label">LIVE ENGINE</span>
        </div>

        <div className="analyzer-panel">
          <label className="field-label" htmlFor="password">
            ENTER PASSWORD
          </label>

          <div className="password-input-wrap">
            <input
              id="password"
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(event) => {
                setPassword(event.target.value)
                setAnalysis(null)
                setError('')
              }}
              onKeyDown={(event) => {
                if (event.key === 'Enter') handleAnalyze()
              }}
              placeholder="Enter a password to evaluate..."
              maxLength={256}
              autoComplete="off"
              spellCheck={false}
            />
            <button
              className="visibility-button"
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
            >
              {showPassword ? 'HIDE' : 'SHOW'}
            </button>
          </div>

          <div className="input-meta">
            <span>PROCESSED FOR ANALYSIS</span>
            <span>{password.length} / 256</span>
          </div>

          <button
            className="primary-button"
            onClick={handleAnalyze}
            disabled={analyzing || !password}
          >
            {analyzing ? 'ANALYZING...' : 'ANALYZE PASSWORD'}
            <span>↗</span>
          </button>

          {error && <p className="error-message">{error}</p>}
        </div>

        {analysis && (
          <div className="results">
            <div className="result-top">
              <div>
                <span className="field-label">SECURITY ASSESSMENT</span>
                <h3 className={`strength-name ${strengthClass}`}>
                  {analysis.strength}
                </h3>
              </div>
              <div className="score-display">
                <strong>{analysis.score}</strong>
                <span>/ 4</span>
              </div>
            </div>

            <div className="strength-track">
              {[0, 1, 2, 3, 4].map((item) => (
                <span
                  key={item}
                  className={item <= analysis.score ? `filled ${strengthClass}` : ''}
                />
              ))}
            </div>

            <div className="metrics-grid">
              <div className="metric">
                <span className="metric-label">LENGTH</span>
                <strong>{analysis.length}</strong>
                <small>characters</small>
              </div>
              <div className="metric">
                <span className="metric-label">UNIQUE CHARACTERS</span>
                <strong>{analysis.composition.unique_characters}</strong>
                <small>distinct characters</small>
              </div>
              <div className="metric">
                <span className="metric-label">EST. ENTROPY</span>
                <strong>{analysis.entropy_bits}</strong>
                <small>theoretical bits</small>
              </div>
              <div className="metric">
                <span className="metric-label">GUESSABILITY</span>
                <strong>{analysis.feedback?.guesses_log10 ?? 'N/A'}</strong>
                <small>log₁₀ guesses (zxcvbn)</small>
              </div>
            </div>

            <p className="metric-note">
              Entropy is a theoretical character-pool estimate, not a
              measure of actual password guessability.
            </p>

            <div className="result-divider" />

            <span className="field-label">CHARACTER COMPOSITION</span>
            <div className="composition-list">
              {[
                ['Lowercase letters', analysis.composition.lowercase],
                ['Uppercase letters', analysis.composition.uppercase],
                ['Numbers', analysis.composition.digits],
                ['Special characters', analysis.composition.symbols],
              ].map(([label, present]) => (
                <div className="composition-item" key={String(label)}>
                  <span>{label}</span>
                  <span className={present ? 'check-present' : 'check-missing'}>
                    {present ? 'PRESENT' : 'MISSING'}
                  </span>
                </div>
              ))}
            </div>

            {analysis.patterns.length > 0 && (
              <>
                <div className="result-divider" />
                <span className="field-label">DETECTED PATTERNS</span>
                <ul className="finding-list">
                  {analysis.patterns.map((pattern) => (
                    <li key={pattern}>{pattern}</li>
                  ))}
                </ul>
              </>
            )}

            <div className="result-divider" />
            <span className="field-label">RECOMMENDATIONS</span>
            <ul className="recommendation-list">
              {analysis.recommendations.map((recommendation, index) => (
                <li key={index}>
                  <span className="recommendation-number">
                    {String(index + 1).padStart(2, '0')}
                  </span>
                  {recommendation}
                </li>
              ))}
            </ul>
          </div>
        )}
      </section>

      <section className="workspace generator-section">
        <div className="section-heading">
          <div>
            <span className="section-index">02 / GENERATION</span>
            <h2>Secure password generator</h2>
          </div>
          <span className="live-label">CSPRNG</span>
        </div>

        <div className="generator-panel">
          <div className="generator-description">
            <h3>Build stronger credentials.</h3>
            <p>
              Generate random passwords using a cryptographically
              secure random number generator.
            </p>
          </div>

          <div className="length-control">
            <label htmlFor="length-slider">PASSWORD LENGTH</label>
            <strong>{length} <small>CHARACTERS</small></strong>
          </div>

          <input
            id="length-slider"
            className="length-slider"
            type="range"
            min="12"
            max="64"
            value={length}
            onChange={(event) => setLength(Number(event.target.value))}
          />

          <button
            className="primary-button"
            onClick={handleGenerate}
            disabled={generating}
          >
            {generating ? 'GENERATING...' : 'GENERATE PASSWORD'}
            <span>↗</span>
          </button>

          {generatedPassword && (
            <div className="generated-output">
              <div>
                <span className="field-label">GENERATED CREDENTIAL</span>
                <p className="generated-password">{generatedPassword}</p>
              </div>
              <button className="copy-button" onClick={handleCopy}>
                {copied ? 'COPIED ✓' : 'COPY'}
              </button>
            </div>
          )}
        </div>
      </section>

      <footer className="footer">
        <span>CIPHERGAUGE © 2026</span>
        <span>PASSWORD INTELLIGENCE & SECURITY ANALYSIS</span>
        <span>BUILT FOR SECURITY</span>
      </footer>
    </main>
  )
}

export default App
