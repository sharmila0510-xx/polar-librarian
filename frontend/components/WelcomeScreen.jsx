import { BookOpen, ShieldCheck, Siren, Zap } from "lucide-react";

const iconMap = { zap: Zap, shield: ShieldCheck, siren: Siren, book: BookOpen };

export default function WelcomeScreen({ prompts, onChoose }) {
  return (
    <div className="welcome">
      <div className="welcome-symbol"><span className="symbol-glow" /><BookOpen size={29} strokeWidth={1.6} /></div>
      <div className="eyebrow">ANTARCTIC FIELD KNOWLEDGE</div>
      <h1>Good day. What do you need<br className="desktop-break" /> help with?</h1>
      <p className="welcome-copy">Ask about station procedures, equipment safety, emergencies, or environmental protocols. Answers will be grounded in your local document library when it is connected.</p>
      <div className="prompt-grid">
        {prompts.map((prompt) => {
          const Icon = iconMap[prompt.icon] || BookOpen;
          return (
            <button className="prompt-card" key={prompt.title} onClick={() => onChoose(prompt.description)}>
              <span className={`prompt-icon ${prompt.icon}`}><Icon size={18} /></span>
              <span className="prompt-text"><strong>{prompt.title}</strong><small>{prompt.description}</small></span>
              <span className="prompt-arrow">↗</span>
            </button>
          );
        })}
      </div>
      <div className="trust-note"><ShieldCheck size={15} /> Designed for local, document-based research</div>
    </div>
  );
}