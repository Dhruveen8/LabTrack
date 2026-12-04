import React, { useState, useCallback } from 'react';

import { ToastContext } from './contextDefinitions';

export const ToastProvider = ({ children }) => {
  const [toasts, setToasts] = useState([]);

  const removeToast = useCallback((id) => {
    setToasts(prev => prev.filter(t => t.id !== id));
  }, []);

  const addToast = useCallback((message, type = 'info', duration = 3000) => {
    const id = Date.now() + Math.random();
    setToasts(prev => [...prev, { id, message, type }]);

    setTimeout(() => {
      removeToast(id);
    }, duration);
  }, [removeToast]);

  return (
    <ToastContext.Provider value={{ addToast }}>
      {children}
      <div style={{
        position: 'fixed',
        bottom: '20px',
        right: '20px',
        maxWidth: 'calc(100% - 40px)',
        zIndex: 9999,
        display: 'flex',
        flexDirection: 'column',
        gap: '8px'
      }}>
        {toasts.map(toast => (
          <div
            key={toast.id}
            role={['error', 'danger'].includes(toast.type) ? 'alert' : 'status'}
            style={{
              padding: '10px 16px',
              borderRadius: '6px',
              color: '#ffffff',
              fontSize: '13px',
              fontWeight: 500,
              boxShadow: '0 4px 6px rgba(0,0,0,0.15)',
              backgroundColor:
                toast.type === 'success' ? '#15803d' :
                toast.type === 'error' || toast.type === 'danger' ? '#b91c1c' :
                toast.type === 'warning' ? '#b45309' : '#1e40af',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              width: 'fit-content',
              maxWidth: '100%',
              alignSelf: 'flex-end',
              overflowWrap: 'anywhere'
            }}
          >
            <span>{toast.message}</span>
            <button
              type="button"
              className="btn btn-inverse btn-icon"
              aria-label="Dismiss notification"
              onClick={() => removeToast(toast.id)}
              style={{
                marginLeft: '12px',
                fontWeight: 'bold'
              }}
            >
              ×
            </button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
};
