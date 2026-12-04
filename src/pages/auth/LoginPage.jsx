import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth, useToast } from '../../context/hooks';
import { SupportContacts } from '../../components/common/SupportContacts';
import { Lock, User, ArrowRight } from 'lucide-react';

export const LoginPage = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const { addToast } = useToast();

  const [emailOrId, setEmailOrId] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  // --- NR-4: Login error state ---
  const [loginError, setLoginError] = useState('');

  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;
    setLoginError('');

    // --- FE-1: Require actual credentials, no fallback defaults ---
    if (!emailOrId.trim() || !password) {
      setLoginError('Please enter your University ID/Email and Password.');
      return;
    }

    setSubmitting(true);
    const result = await login(emailOrId.trim(), password);
    setSubmitting(false);
    if (!result?.success) {
      setLoginError(typeof result?.error === 'string' ? result.error : 'Unable to sign in. Please try again.');
      return;
    }
    addToast('Signed in successfully.', 'success');
    navigate('/', { replace: true });
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        backgroundColor: '#f8fafc',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '1.5rem'
      }}
    >
      {/* Official Top Institutional Banner */}
      <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
        <Link to="/" aria-label="LabTrack home">
          <img
            src="/labtrack-chip.svg"
            alt=""
            width="72"
            height="72"
            className="auth-brand-icon"
          />
        </Link>
        <h1 className="auth-brand-name">LabTrack</h1>
        <p style={{ fontSize: '0.875rem', color: '#64748b', fontWeight: 500, marginTop: '0.25rem' }}>
          Smart Laboratory Equipment Management System
        </p>
        <div style={{ fontSize: '0.75rem', color: '#1e40af', fontWeight: 600, marginTop: '0.35rem' }}>
          OFFICIAL UNIVERSITY SINGLE SIGN-ON PORTAL
        </div>
      </div>

      {/* Main Login Portal Box */}
      <div
        style={{
          width: '100%',
          maxWidth: '440px',
          backgroundColor: '#ffffff',
          border: '1px solid #e2e8f0',
          borderRadius: '10px',
          boxShadow: '0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -2px rgba(0,0,0,0.05)',
          overflow: 'hidden'
        }}
      >
        <div
          style={{
            padding: '1rem 1.5rem',
            backgroundColor: '#1e3a8a',
            color: '#ffffff',
            borderBottom: '1px solid #1e40af',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between'
          }}
        >
          <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>Account Authentication</span>

        </div>

        <div style={{ padding: '1.5rem' }}>
          <form onSubmit={handleLoginSubmit}>
            {/* --- NR-4: Error banner --- */}
            {loginError && (
              <div role="alert" style={{
                backgroundColor: '#fef2f2',
                border: '1px solid #fecaca',
                color: '#991b1b',
                padding: '0.65rem',
                borderRadius: '6px',
                marginBottom: '1rem',
                fontSize: '0.85rem'
              }}>
                {loginError}
              </div>
            )}

            <div className="form-group">
              <label htmlFor="login-username" className="form-label">University ID / Email Address</label>
              <div style={{ position: 'relative' }}>
                <User size={16} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#64748b' }} />
                <input
                  type="text"
                  className="form-control"
                  style={{ paddingLeft: '34px' }}
                  autoComplete="username"
                  id="login-username"
                  value={emailOrId}
                  onChange={(e) => setEmailOrId(e.target.value)}
                />
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="login-password" className="form-label">Password</label>
              <div style={{ position: 'relative' }}>
                <Lock size={16} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#64748b' }} />
                <input
                  type="password"
                  className="form-control"
                  style={{ paddingLeft: '34px' }}
                  autoComplete="current-password"
                  id="login-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
            </div>

            <details className="password-help">
              <summary>Forgot your password?</summary>
              <SupportContacts fallback="Contact your university IT helpdesk to reset your password." />
            </details>

            <button type="submit" disabled={submitting} className="btn btn-primary" style={{ width: '100%', marginBottom: '1rem' }}>
              {submitting ? 'Signing in…' : 'Sign In to Portal'} <ArrowRight size={16} />
            </button>

            <div style={{ textAlign: 'center', fontSize: '0.85rem', color: '#475569' }}>
              Don't have an account? <Link to="/register" style={{ color: '#1e40af', fontWeight: 600, textDecoration: 'none' }}>Register here</Link>
            </div>
          </form>

        </div>

        <div style={{ padding: '0.75rem', backgroundColor: '#f8fafc', borderTop: '1px solid #e2e8f0', textAlign: 'center', fontSize: '0.75rem', color: '#64748b' }}>
          University Information Technology Services
        </div>
      </div>
    </div>
  );
};
