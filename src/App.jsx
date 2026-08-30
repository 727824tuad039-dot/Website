import { useEffect, useMemo, useState } from 'react';
import { Bell, BookOpen, CheckCircle2, ChevronRight, CircleHelp, Headphones, MessageSquareText, Mic, Phone, ShieldCheck, Sparkles, Volume2, Wallet, ShieldAlert, Settings2, House, Users, ScanSearch } from 'lucide-react';
import { auditItems, impactStats, translations } from './data/content.js';
import LanguageSelector from './components/LanguageSelector.jsx';
import VoiceAssistant from './components/VoiceAssistant.jsx';
import StepGuide from './components/StepGuide.jsx';
import Modal from './components/Modal.jsx';
import './styles.css';

const defaultSettings = {
  language: 'en',
  textSize: 'normal',
  highContrast: false,
  reducedMotion: false,
  voiceGuidance: true,
  seniorMode: false
};

const storageKey = 'sahayaa-preferences';

const navItems = [
  { key: 'home', labelKey: 'home', icon: House },
  { key: 'senior', labelKey: 'seniorMode', icon: Users },
  { key: 'how', labelKey: 'howItWorks', icon: BookOpen },
  { key: 'safety', labelKey: 'safety', icon: ShieldCheck },
  { key: 'access', labelKey: 'accessibility', icon: Settings2 }
];

function App() {
  const [settings, setSettings] = useState(() => {
    const saved = localStorage.getItem(storageKey);
    return saved ? { ...defaultSettings, ...JSON.parse(saved) } : defaultSettings;
  });
  const [language, setLanguage] = useState(settings.language);
  const [currentTab, setCurrentTab] = useState('home');
  const [seniorMode, setSeniorMode] = useState(settings.seniorMode);
  const [showStuckModal, setShowStuckModal] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [taskStep, setTaskStep] = useState(1);
  const [isTaskComplete, setIsTaskComplete] = useState(false);
  const [voiceOutput, setVoiceOutput] = useState('');
  const [scamOpen, setScamOpen] = useState(false);
  const [activeAction, setActiveAction] = useState('Pay a Bill');

  const t = translations[language] || translations.en;

  useEffect(() => {
    localStorage.setItem(storageKey, JSON.stringify(settings));
  }, [settings]);

  useEffect(() => {
    setLanguage(settings.language);
    setSeniorMode(settings.seniorMode);
  }, [settings]);

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  const appClasses = useMemo(() => {
    const classes = ['app-shell'];
    if (seniorMode) classes.push('senior-mode');
    if (settings.highContrast) classes.push('high-contrast');
    if (settings.textSize === 'large') classes.push('text-size-large');
    if (settings.textSize === 'extraLarge') classes.push('text-size-xl');
    return classes.join(' ');
  }, [seniorMode, settings.highContrast, settings.textSize]);

  const updateSetting = (key, value) => {
    setSettings((prev) => ({ ...prev, [key]: value }));
  };

  const handleVoiceCommand = (text) => {
    const normalized = text.toLowerCase();
    if (normalized.includes('pay') && normalized.includes('bill')) {
      setCurrentTab('senior');
      setActiveAction('Pay a Bill');
      setTaskStep(1);
      setIsTaskComplete(false);
      setVoiceOutput('Pay my electricity bill');
      return;
    }
    if (normalized.includes('message') || normalized.includes('messages')) {
      setVoiceOutput('Checking messages');
      return;
    }
    if (normalized.includes('help')) {
      setShowStuckModal(true);
      setVoiceOutput('You can ask me for help at any time');
      return;
    }
    if (normalized.includes('language')) {
      setShowSettings(true);
      setVoiceOutput('Language settings opened');
      return;
    }
    if (normalized.includes('check') && normalized.includes('message')) {
      setScamOpen(true);
      setVoiceOutput('Checking suspicious message');
      return;
    }
  };

  const guidedSteps = [
    { text: 'Let\'s find your electricity bill.' },
    { text: 'Enter your consumer number.' },
    { text: 'Check your bill amount.' },
    { text: 'Confirm payment.' }
  ];

  const taskTitle = 'PAY ELECTRICITY BILL';

  const handleContinue = () => {
    if (taskStep < 4) {
      setTaskStep((prev) => prev + 1);
      return;
    }
    setIsTaskComplete(true);
  };

  const handleBack = () => {
    setTaskStep((prev) => Math.max(1, prev - 1));
  };

  const handleStuck = () => setShowStuckModal(true);

  return (
    <div className={appClasses}>
      <header className="top-nav">
        <div className="nav-inner">
          <div className="logo-mark" aria-label="SAHAYAA logo">
            <span className="logo-badge"><Sparkles size={18} /></span>
            SAHAYAA
          </div>

          <nav className="nav-links" aria-label="Main navigation">
            {navItems.map(({ key, labelKey, icon: Icon }) => (
              <button
                key={key}
                type="button"
                className={`nav-link ${currentTab === key ? 'active' : ''}`}
                onClick={() => setCurrentTab(key)}
              >
                <Icon size={16} style={{ display: 'inline-block', marginRight: '0.45rem', verticalAlign: 'middle' }} />
                {t[labelKey]}
              </button>
            ))}
          </nav>

          <button type="button" className="secondary-button" onClick={() => setShowSettings(true)} aria-label="Open accessibility settings">
            <Settings2 size={18} />
            {t.accessibility}
          </button>
        </div>
      </header>

      <main className="main-content">
        {currentTab === 'home' && (
          <section className="section-wrap">
            <div className="hero-card">
              <div className="hero-grid">
                <div>
                  <div className="pill">Voice-first, confidence-first</div>
                  <h1 className="section-title">{t.heroTitle}</h1>
                  <p className="section-subtitle">{t.heroSubtitle}</p>
                  <div className="hero-actions">
                    <button type="button" className="cta-button" onClick={() => { setSeniorMode(true); setCurrentTab('senior'); }}>
                      {t.trySeniorMode}
                    </button>
                    <button type="button" className="secondary-button" onClick={() => setCurrentTab('senior')}>
                      <Mic size={18} />
                      {t.talkToSahayaa}
                    </button>
                  </div>
                </div>

                <div className="demo-window" aria-label="Product demo interface preview">
                  <div className="demo-window-header">
                    <span className="dot red" />
                    <span className="dot yellow" />
                    <span className="dot green" />
                  </div>
                  <div className="demo-panel">
                    <div className="pill">Senior Mode</div>
                    <div className="prompt-card">
                      <strong>{t.greeting}</strong>
                      <p style={{ margin: '0.5rem 0 0.2rem', color: 'var(--muted)' }}>{t.dashboardQuestion}</p>
                    </div>
                    <div className="radio-row">
                      <button type="button" className="small-tab active">{t.payBill}</button>
                      <button type="button" className="small-tab">{t.readMessages}</button>
                    </div>
                    <div style={{ marginTop: '1rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.8rem' }}>
                      <button type="button" className="large-mic" style={{ width: '74px', height: '74px', fontSize: '1.8rem' }}>
                        <Mic size={30} />
                      </button>
                      <div style={{ flex: 1 }}>
                        <div style={{ fontSize: '0.9rem', color: '#dfeae4', opacity: 0.9 }}>Voice suggestion</div>
                        <div style={{ fontSize: '1.05rem', color: '#ffffff' }}>{t.genericCommand}</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="benefits-grid">
              <article className="info-card">
                <div className="icon-wrap"><Mic size={24} /></div>
                <h3>{t.speakTyping}</h3>
                <p>Speak your request instead of typing long forms or reading blocked screens.</p>
              </article>
              <article className="info-card">
                <div className="icon-wrap"><CheckCircle2 size={24} /></div>
                <h3>{t.oneStep}</h3>
                <p>Every screen focuses on one action, one question, and one clear next step.</p>
              </article>
              <article className="info-card">
                <div className="icon-wrap"><CircleHelp size={24} /></div>
                <h3>{t.helpStuck}</h3>
                <p>Friendly help always appears when a user feels unsure or confused.</p>
              </article>
            </div>
          </section>
        )}

        {currentTab === 'senior' && (
          <section className="section-wrap" aria-labelledby="senior-mode-title">
            <div className="hero-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: '1rem', alignItems: 'center', padding: '1.3rem 1.3rem 0' }}>
                <div>
                  <p className="pill">Senior Mode</p>
                  <h2 id="senior-mode-title" className="section-title" style={{ fontSize: '2.7rem', marginTop: '0.6rem' }}>{t.greeting}</h2>
                </div>
                <div className="senior-toggle" aria-label="Senior mode toggle">
                  <span style={{ fontWeight: 700 }}>{seniorMode ? 'On' : 'Off'}</span>
                  <button
                    type="button"
                    className={`toggle-pill ${seniorMode ? 'on' : ''}`}
                    aria-pressed={seniorMode}
                    onClick={() => setSeniorMode((prev) => !prev)}
                    aria-label="Toggle senior mode"
                  >
                    <span className="thumb" />
                  </button>
                </div>
              </div>

              <div style={{ padding: '0 1.3rem 1.3rem' }}>
                <p className="section-subtitle" style={{ fontSize: '1.3rem', margin: '0.25rem 0 1.1rem' }}>{t.dashboardQuestion}</p>
                <div className="action-grid">
                  {[
                    { label: t.payBill, icon: Wallet, primary: true },
                    { label: t.checkService, icon: ScanSearch },
                    { label: t.readMessages, icon: MessageSquareText },
                    { label: t.getHelp, icon: CircleHelp },
                    { label: t.scamCheck, icon: ShieldAlert }
                  ].map(({ label, icon: Icon, primary }) => (
                    <button
                      type="button"
                      key={label}
                      onClick={() => {
                        setActiveAction(label);
                        setCurrentTab('senior');
                        setTaskStep(1);
                        setIsTaskComplete(false);
                      }}
                      className={`action-card ${primary ? 'primary' : ''}`}
                      aria-label={label}
                    >
                      <span className="action-icon"><Icon size={26} /></span>
                      <div>
                        <h3>{label}</h3>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: 'var(--muted)' }}>
                          <span>Open</span>
                          <ChevronRight size={16} />
                        </div>
                      </div>
                    </button>
                  ))}
                </div>

                <div className="voice-row">
                  <div>
                    <div className="status-badge" style={{ marginBottom: '0.5rem', display: 'inline-flex' }}>
                      <Headphones size={16} />
                      {settings.voiceGuidance ? 'Voice guidance on' : 'Voice guidance off'}
                    </div>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <VoiceAssistant
                      language={language}
                      onCommand={handleVoiceCommand}
                      onSpeechResult={setVoiceOutput}
                    />
                  </div>
                </div>

                {voiceOutput ? (
                  <div className="message-card" style={{ marginTop: '1rem' }} aria-live="polite">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                      <Volume2 size={18} />
                      <strong>{voiceOutput}</strong>
                    </div>
                  </div>
                ) : null}
              </div>
            </div>

            <div className="message-card" style={{ marginTop: '1rem' }}>
              <h3 style={{ marginTop: 0, marginBottom: '0.6rem' }}>{t.trustTitle}</h3>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.7rem' }}>
                <button type="button" className="mini-button"><Phone size={18} /> {t.askHelp}</button>
                <button type="button" className="mini-button"><Phone size={18} /> {t.call}</button>
                <button type="button" className="mini-button"><Bell size={18} /> {t.sendHelpRequest}</button>
              </div>
            </div>

            <div style={{ marginTop: '1rem' }}>
              {isTaskComplete ? (
                <div className="message-card" style={{ background: 'linear-gradient(135deg, rgba(27,140,105,0.08), rgba(255,255,255,0.85))' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.7rem', marginBottom: '0.7rem' }}>
                    <CheckCircle2 size={28} color='var(--success)' />
                    <h3 style={{ margin: 0 }}>{t.successTitle}</h3>
                  </div>
                  <p>{t.successMessage}</p>
                  <div className="modal-actions" style={{ justifyContent: 'flex-start' }}>
                    <button type="button" className="cta-button" onClick={() => { setCurrentTab('home'); setIsTaskComplete(false); setTaskStep(1); }}>{t.backToHome}</button>
                    <button type="button" className="secondary-button" onClick={() => setVoiceOutput('Your electricity bill is paid successfully.')}>{t.readConfirmation}</button>
                  </div>
                </div>
              ) : (
                <StepGuide
                  currentStep={taskStep}
                  totalSteps={4}
                  title={taskTitle}
                  steps={guidedSteps}
                  onContinue={handleContinue}
                  onBack={handleBack}
                  onStuck={handleStuck}
                  onListen={() => setVoiceOutput('Let’s find your electricity bill.')} 
                />
              )}
            </div>
          </section>
        )}

        {currentTab === 'how' && (
          <section className="section-wrap">
            <div className="hero-card" style={{ padding: '1.3rem' }}>
              <h2 className="section-title" style={{ fontSize: '2.4rem' }}>How It Works</h2>
              <div className="benefits-grid">
                <article className="info-card">
                  <div className="icon-wrap"><Mic size={24} /></div>
                  <h3>Say what you need</h3>
                  <p>Users can speak naturally, without remembering complicated menus or forms.</p>
                </article>
                <article className="info-card">
                  <div className="icon-wrap"><BookOpen size={24} /></div>
                  <h3>One clear next step</h3>
                  <p>The product explains only the action needed right now, so there is no overwhelm.</p>
                </article>
                <article className="info-card">
                  <div className="icon-wrap"><ShieldCheck size={24} /></div>
                  <h3>Safe and guided</h3>
                  <p>There is clear help, scam checks, and trusted-person support built right in.</p>
                </article>
              </div>
            </div>
          </section>
        )}

        {currentTab === 'safety' && (
          <section className="section-wrap">
            <div className="hero-card" style={{ padding: '1.2rem' }}>
              <h2 className="section-title" style={{ fontSize: '2.4rem' }}>Scam Shield</h2>
              <div className="message-card warning">
                <p style={{ fontSize: '1.1rem', fontWeight: 700 }}>{t.scamWarning}</p>
                <ul style={{ margin: '0.8rem 0 0', paddingLeft: '1.2rem', color: 'var(--muted)', lineHeight: 1.8 }}>
                  <li>{t.scamReason1}</li>
                  <li>{t.scamReason2}</li>
                  <li>{t.scamReason3}</li>
                </ul>
                <div className="modal-actions" style={{ marginTop: '1rem' }}>
                  <button type="button" className="cta-button" onClick={() => setScamOpen(true)}>Check with Sahayaa</button>
                  <button type="button" className="secondary-button">{t.scamActionDelete}</button>
                </div>
              </div>
            </div>
          </section>
        )}

        {currentTab === 'access' && (
          <section className="section-wrap">
            <div className="hero-card" style={{ padding: '1.2rem' }}>
              <h2 className="section-title" style={{ fontSize: '2.4rem' }}>{t.accessibilityPromise}</h2>
              <div className="audit-grid">
                {auditItems.map((item) => (
                  <div key={item} className="audit-item">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.7rem' }}>
                      <CheckCircle2 size={20} color='var(--success)' />
                      <h3 style={{ margin: 0 }}>{item}</h3>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        <section className="section-wrap" aria-labelledby="impact-title">
          <div className="impact-row">
            <div className="hero-card" style={{ padding: '1.3rem' }}>
              <div className="pill">Impact</div>
              <h2 id="impact-title" className="section-title" style={{ fontSize: '2.2rem', marginTop: '0.7rem' }}>{t.impactTitle}</h2>
              <div className="stat-grid">
                {impactStats.map((stat) => (
                  <div key={stat.label} className="metric-card">
                    <strong>{stat.value}</strong>
                    <h3>{stat.label}</h3>
                    <p>{stat.detail}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="hero-card" style={{ padding: '1.3rem' }}>
              <p className="pill">Comparison</p>
              <h3 style={{ margin: '1rem 0', fontSize: '2rem' }}>Traditional digital service</h3>
              <div className="message-card" style={{ marginBottom: '0.8rem' }}>
                <p>12 choices → 6 fields → 4 confusing screens</p>
              </div>
              <h3 style={{ margin: '1rem 0', fontSize: '2rem' }}>SAHAYAA</h3>
              <div className="message-card">
                <p>3 choices → guided steps → spoken instructions</p>
              </div>
            </div>
          </div>
        </section>

        <section className="section-wrap" aria-labelledby="story-mode-title">
          <div className="hero-card" style={{ padding: '1.2rem' }}>
            <div className="story-grid">
              <div>
                <p className="pill">Demo story</p>
                <h2 id="story-mode-title" className="section-title" style={{ fontSize: '2.5rem', marginTop: '0.7rem' }}>{t.storyTitle}</h2>
                <p className="section-subtitle" style={{ fontSize: '1.15rem' }}>{t.storyDescription}</p>
              </div>
              <div className="demo-card">
                <ol style={{ margin: 0, paddingLeft: '1.2rem', lineHeight: 2, fontSize: '1.15rem', color: 'var(--ink)' }}>
                  {t.storySteps.map((step, index) => (
                    <li key={step}>
                      <span style={{ fontWeight: 700 }}>{index + 1}. </span>
                      {step}
                    </li>
                  ))}
                </ol>
              </div>
            </div>
          </div>
        </section>
      </main>

      <button type="button" className="stuck-button" onClick={() => setShowStuckModal(true)} aria-label="Open help and recovery options">
        🆘 I&apos;m Stuck
      </button>

      <nav className="mobile-nav" aria-label="Mobile navigation">
        {navItems.slice(0, 4).map(({ key, labelKey, icon: Icon }) => (
          <button type="button" key={key} className={`bottom-link ${currentTab === key ? 'active' : ''}`} onClick={() => setCurrentTab(key)}>
            <Icon size={18} />
            <div>{t[labelKey]}</div>
          </button>
        ))}
      </nav>

      {showSettings && (
        <div className="modal-overlay" aria-label="Accessibility settings panel">
          <div className="modal-panel">
            <div className="modal-header">
              <h2 style={{ margin: 0 }}>Accessibility Settings</h2>
              <button type="button" className="secondary-button" onClick={() => setShowSettings(false)} aria-label="Close settings">Close</button>
            </div>

            <div className="setting-row">
              <span style={{ fontWeight: 700 }}>{t.textSize}</span>
              <div className="setting-group">
                {['normal', 'large', 'extraLarge'].map((size) => (
                  <button
                    key={size}
                    type="button"
                    className={`setting-chip ${settings.textSize === size ? 'active' : ''}`}
                    onClick={() => {
                      setSettings((prev) => ({ ...prev, textSize: size }));
                    }}
                  >
                    {t[size === 'normal' ? 'normal' : size === 'large' ? 'large' : 'extraLarge']}
                  </button>
                ))}
              </div>
            </div>

            <div className="setting-row">
              <span style={{ fontWeight: 700 }}>{t.voiceGuidance}</span>
              <div className="setting-group">
                <button type="button" className={`setting-chip ${settings.voiceGuidance ? 'active' : ''}`} onClick={() => updateSetting('voiceGuidance', true)}>{t.on}</button>
                <button type="button" className={`setting-chip ${!settings.voiceGuidance ? 'active' : ''}`} onClick={() => updateSetting('voiceGuidance', false)}>{t.off}</button>
              </div>
            </div>

            <div className="setting-row">
              <span style={{ fontWeight: 700 }}>{t.highContrast}</span>
              <div className="setting-group">
                <button type="button" className={`setting-chip ${settings.highContrast ? 'active' : ''}`} onClick={() => updateSetting('highContrast', true)}>{t.on}</button>
                <button type="button" className={`setting-chip ${!settings.highContrast ? 'active' : ''}`} onClick={() => updateSetting('highContrast', false)}>{t.off}</button>
              </div>
            </div>

            <div className="setting-row">
              <span style={{ fontWeight: 700 }}>{t.reducedMotion}</span>
              <div className="setting-group">
                <button type="button" className={`setting-chip ${settings.reducedMotion ? 'active' : ''}`} onClick={() => updateSetting('reducedMotion', true)}>{t.on}</button>
                <button type="button" className={`setting-chip ${!settings.reducedMotion ? 'active' : ''}`} onClick={() => updateSetting('reducedMotion', false)}>{t.off}</button>
              </div>
            </div>

            <div className="setting-row">
              <span style={{ fontWeight: 700 }}>{t.language}</span>
              <LanguageSelector
                value={language}
                onChange={(value) => {
                  setLanguage(value);
                  updateSetting('language', value);
                }}
              />
            </div>
          </div>
        </div>
      )}

      {showStuckModal && (
        <Modal
          title="I’m stuck"
          subtitle="Don’t worry. You haven’t done anything wrong."
          onClose={() => setShowStuckModal(false)}
          actions={[
            <button key="explain" type="button" className="secondary-button" onClick={() => setVoiceOutput('This screen helps you choose an action. You can tap one option or ask for help.')}>Explain this screen</button>,
            <button key="read" type="button" className="secondary-button" onClick={() => setVoiceOutput('The main action is to choose pay a bill.')} >Read this aloud</button>,
            <button key="back" type="button" className="secondary-button" onClick={() => setShowStuckModal(false)}>Go back</button>,
            <button key="home" type="button" className="secondary-button" onClick={() => { setCurrentTab('home'); setShowStuckModal(false); }}>Start again</button>,
            <button key="trusted" type="button" className="cta-button" onClick={() => { setShowStuckModal(false); setCurrentTab('senior'); }}>Contact my trusted person</button>
          ]}
        />
      )}

      {scamOpen && (
        <Modal
          title="Scam Warning"
          subtitle="This message looks suspicious."
          onClose={() => setScamOpen(false)}
          actions={[
            <button key="delete" type="button" className="secondary-button" onClick={() => setScamOpen(false)}>{t.scamActionDelete}</button>,
            <button key="understand" type="button" className="secondary-button" onClick={() => setScamOpen(false)}>{t.scamActionUnderstand}</button>,
            <button key="learn" type="button" className="cta-button" onClick={() => setVoiceOutput('Never share OTP, PIN, or password. If a message is urgent, pause and verify through an official channel.')}>{t.scamActionLearn}</button>
          ]}
        />
      )}
    </div>
  );
}

export default App;
