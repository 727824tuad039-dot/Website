import { ArrowLeft, CheckCircle2, CircleHelp, Mic, Volume2 } from 'lucide-react';

export default function StepGuide({ currentStep, totalSteps, title, steps, onContinue, onBack, onStuck, onListen }) {
  const activeIndex = Math.min(currentStep - 1, steps.length - 1);
  const activeStep = steps[activeIndex] || steps[0];
  const progress = ((currentStep - 1) / totalSteps) * 100;

  return (
    <div className="message-card" style={{ marginTop: '1rem' }}>
      <div className="pill" style={{ marginBottom: '0.8rem' }}>{title}</div>
      <h3 style={{ margin: '0 0 0.5rem', fontSize: '2rem', letterSpacing: '-0.04em' }}>
        Step {currentStep} of {totalSteps}
      </h3>
      <div className="progress-bar" aria-label="Task progress">
        <span style={{ width: `${progress}%` }} />
      </div>
      <p style={{ margin: '0.5rem 0 1rem', color: 'var(--muted)', fontSize: '1.1rem', lineHeight: 1.5 }}>
        {activeStep.text}
      </p>

      {activeStep.options ? (
        <div className="option-list">
          {activeStep.options.map((option, idx) => (
            <button key={idx} type="button" className="option-button" aria-label={option}>
              <span>{option}</span>
              <span aria-hidden="true">→</span>
            </button>
          ))}
        </div>
      ) : null}

      <div className="modal-actions" style={{ justifyContent: 'space-between', marginTop: '1.1rem' }}>
        <button type="button" className="secondary-button" onClick={onBack}>
          <ArrowLeft size={18} />
          Back
        </button>
        <div style={{ display: 'flex', gap: '0.7rem', flexWrap: 'wrap' }}>
          <button type="button" className="mini-button" onClick={onListen}>
            <Mic size={18} />
            Listen
          </button>
          <button type="button" className="mini-button" onClick={onStuck}>
            <CircleHelp size={18} />
            I&apos;m stuck
          </button>
          <button type="button" className="cta-button" onClick={onContinue}>
            <Volume2 size={18} />
            Continue
          </button>
        </div>
      </div>
    </div>
  );
}
