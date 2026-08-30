export default function LanguageSelector({ value, onChange, vertical = false }) {
  const languages = [
    { code: 'en', label: 'English' },
    { code: 'ta', label: 'தமிழ்' },
    { code: 'hi', label: 'हिन्दी' }
  ];

  return (
    <div style={{ display: 'flex', flexDirection: vertical ? 'column' : 'row', gap: '0.55rem', flexWrap: 'wrap' }}>
      {languages.map((lang) => (
        <button
          key={lang.code}
          type="button"
          aria-label={`Switch language to ${lang.label}`}
          className={`setting-chip ${value === lang.code ? 'active' : ''}`}
          onClick={() => onChange(lang.code)}
        >
          {lang.label}
        </button>
      ))}
    </div>
  );
}
