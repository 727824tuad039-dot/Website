import { useEffect, useRef, useState } from 'react';
import { Mic, Volume2 } from 'lucide-react';

export default function VoiceAssistant({ language, onCommand, onSpeechResult }) {
  const [listening, setListening] = useState(false);
  const [supported, setSupported] = useState(false);
  const [fallbackText, setFallbackText] = useState('');
  const recognitionRef = useRef(null);

  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      setSupported(true);
      const recognition = new SpeechRecognition();
      recognition.lang = language === 'ta' ? 'ta-IN' : language === 'hi' ? 'hi-IN' : 'en-US';
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.onstart = () => setListening(true);
      recognition.onerror = () => setListening(false);
      recognition.onend = () => setListening(false);
      recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        onSpeechResult(transcript);
        onCommand(transcript);
      };
      recognitionRef.current = recognition;
    }
  }, [language, onCommand, onSpeechResult]);

  const handleStart = () => {
    if (recognitionRef.current) {
      recognitionRef.current.start();
      return;
    }

    const mockText = window.prompt('Type what you want to do:', 'Pay my electricity bill');
    if (mockText && mockText.trim()) {
      onSpeechResult(mockText);
      onCommand(mockText);
      setFallbackText(mockText);
    }
  };

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <button
        type="button"
        aria-label="Use voice command"
        className={`large-mic ${listening ? 'listening' : ''}`}
        onClick={handleStart}
      >
        <Mic size={42} />
      </button>

      <div aria-live="polite" style={{ fontSize: '1.1rem', fontWeight: 700, minHeight: '1.5em' }}>
        {listening ? 'I\'m listening...' : supported ? 'Ready when you are' : 'Voice help is not available here'}
      </div>

      {fallbackText ? (
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', background: 'rgba(45,106,79,0.05)', padding: '0.75rem 1rem', borderRadius: '1rem' }}>
          <Volume2 size={18} />
          <span>{fallbackText}</span>
        </div>
      ) : null}
    </div>
  );
}
