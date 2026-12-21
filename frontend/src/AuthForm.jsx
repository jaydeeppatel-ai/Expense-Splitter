import { useState } from 'react'
import { login, signup } from './api'

export default function AuthForm({
  notice,
  onClearNotice,
  onLoginSuccess,
}) {
  const [mode, setMode] = useState('login')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [submitting, setSubmitting] = useState(false)

  function switchMode(nextMode) {
    if (submitting || mode === nextMode) return
    setMode(nextMode)
    setError('')
    setSuccess('')
    onClearNotice()
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (submitting) return

    setError('')
    setSuccess('')
    onClearNotice()
    setSubmitting(true)

    try {
      if (mode === 'signup') {
        await signup({ name, email, password })
        setPassword('')
        setName('')
        setMode('login')
        setSuccess('Account created. Please log in.')
      } else {
        const data = await login({ email, password })
        setPassword('')
        onLoginSuccess(data.access_token)
      }
    } catch (err) {
      setError(err.message || 'Something went wrong. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  const isSignup = mode === 'signup'
  const statusNotice = success || notice

  return (
    <section className="card">
      <div className="mode-toggle" role="group" aria-label="Authentication mode">
        <button
          type="button"
          aria-pressed={!isSignup}
          className={!isSignup ? 'tab active' : 'tab'}
          disabled={submitting}
          onClick={() => switchMode('login')}
        >
          Log In
        </button>
        <button
          type="button"
          aria-pressed={isSignup}
          className={isSignup ? 'tab active' : 'tab'}
          disabled={submitting}
          onClick={() => switchMode('signup')}
        >
          Sign Up
        </button>
      </div>

      <h2>{isSignup ? 'Create an account' : 'Log in'}</h2>

      {statusNotice ? (
        <p className={success ? 'notice' : 'warning'} role="status">
          {statusNotice}
        </p>
      ) : null}

      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}

      <form onSubmit={handleSubmit} className="stack">
        {isSignup ? (
          <label className="field">
            <span>Name</span>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              autoComplete="name"
              maxLength={100}
              required
              disabled={submitting}
            />
          </label>
        ) : null}

        <label className="field">
          <span>Email</span>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoComplete="email"
            required
            disabled={submitting}
          />
        </label>

        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete={isSignup ? 'new-password' : 'current-password'}
            minLength={isSignup ? 8 : undefined}
            required
            disabled={submitting}
          />
          {isSignup ? (
            <span className="hint">At least 8 characters.</span>
          ) : null}
        </label>

        <button type="submit" className="primary-btn" disabled={submitting}>
          {submitting
            ? isSignup
              ? 'Signing up...'
              : 'Logging in...'
            : isSignup
              ? 'Sign Up'
              : 'Log In'}
        </button>
      </form>
    </section>
  )
}
