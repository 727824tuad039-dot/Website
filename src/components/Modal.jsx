import { X } from 'lucide-react';

export default function Modal({ title, subtitle, children, onClose, actions }) {
  return (
    <div className="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="modal-title">
      <div className="modal-panel">
        <div className="modal-header">
          <div>
            <p className="pill" id="modal-title">Help</p>
            <h2 style={{ margin: '0.7rem 0 0', fontSize: '2rem', letterSpacing: '-0.04em' }}>{title}</h2>
          </div>
          <button type="button" aria-label="Close help dialog" className="secondary-button" onClick={onClose}>
            <X size={18} />
          </button>
        </div>
        {subtitle ? <p style={{ color: 'var(--muted)', marginTop: '0.7rem', lineHeight: 1.6 }}>{subtitle}</p> : null}
        <div style={{ marginTop: '1rem' }}>{children}</div>
        {actions ? <div className="modal-actions">{actions}</div> : null}
      </div>
    </div>
  );
}
