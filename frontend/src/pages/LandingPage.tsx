import React, { useState } from 'react';
import { 
  Sparkles, Languages, Shield, BrainCircuit, HardDrive, 
  Volume2, Database, ArrowRight, CheckCircle, ChevronDown 
} from 'lucide-react';

interface LandingPageProps {
  onGetStarted: () => void;
}

export default function LandingPage({ onGetStarted }: LandingPageProps) {
  const [activeFaq, setActiveFaq] = useState<number | null>(null);

  const supportedLanguages = [
    { name: "Tamil", native: "தமிழ்" },
    { name: "Telugu", native: "తెలుగు" },
    { name: "Kannada", native: "ಕನ್ನಡ" },
    { name: "Hindi", native: "हिन्दी" },
    { name: "Bengali", native: "বাংলা" },
    { name: "Marathi", native: "मराठी" },
    { name: "Gujarati", native: "ગુજરાતી" },
    { name: "Punjabi", native: "ਪੰਜਾਬੀ" },
    { name: "Odia", native: "ଓଡ଼ିଆ" },
    { name: "Assamese", native: "অসমীয়া" },
    { name: "Sanskrit", native: "संस्कृतम्" },
    { name: "Urdu", native: "اردو" },
    { name: "English", native: "English" }
  ];

  const features = [
    {
      icon: <BrainCircuit className="h-6 w-6 text-blue-400" />,
      title: "RAG Knowledge Injection",
      desc: "Dynamically pulls grammatical structures, terminology mapping tables, and phrase definitions to feed the LLM before generating Malayalam output."
    },
    {
      icon: <Database className="h-6 w-6 text-emerald-400" />,
      title: "Translation Memory Engine",
      desc: "Instantly retrieves matching past translations and fuzzy corrections. Minimizes duplicate LLM calls and guarantees exact compliance with verified translations."
    },
    {
      icon: <HardDrive className="h-6 w-6 text-indigo-400" />,
      title: "100% Offline & Local",
      desc: "Uses Ollama and local vector databases to guarantee ultimate privacy. No external API endpoints or internet data exposure."
    },
    {
      icon: <Volume2 className="h-6 w-6 text-purple-400" />,
      title: "Speech AI Integration",
      desc: "Includes speech-to-text dictation and high-fidelity text-to-speech audio rendering. Ideal for conversational training."
    },
    {
      icon: <Languages className="h-6 w-6 text-amber-400" />,
      title: "Automatic Script Detection",
      desc: "Recognizes the source script (Devanagari, Dravidian scripts, Arabic, Latin) and regional script variables instantly."
    },
    {
      icon: <Shield className="h-6 w-6 text-rose-400" />,
      title: "Enterprise Mode Switching",
      desc: "Configure translations for Legal, Medical, Academic, Business, Technical, or Administrative domains using separate RAG pipelines."
    }
  ];

  const faqs = [
    {
      q: "Does LinguaM require internet connectivity?",
      a: "No. The entire system is engineered to run locally. It uses a local PostgreSQL database, local ChromaDB instances, and local Ollama nodes. Text-to-speech and speech-to-text fall back to native synthetic waves and Whisper libraries locally."
    },
    {
      q: "What local LLMs are supported?",
      a: "LinguaM connects to Ollama, allowing you to easily toggle between models like Gemma 3, Llama 3.1, Qwen, and Mistral depending on your local GPU configuration."
    },
    {
      q: "How does the Retrieval-Augmented Generation (RAG) system work?",
      a: "When you upload files (like PDFs, TXT files, or CSVs) in the Admin Panel, the backend splits the text into chunks, computes vectors via embedding models, and indexes them in ChromaDB. When a translation is requested, we search for context matching that domain and inject it into the prompt template."
    },
    {
      q: "How does the Feedback Learning System function?",
      a: "When a user submits a corrected translation, it is saved to our feedbacks collection and immediately vectorized and stored in ChromaDB. In subsequent translations, the RAG query retrieves these corrections and teaches the LLM the correct phrase mapping."
    }
  ];

  return (
    <div className="flex-1 relative">
      {/* Hero Section */}
      <section className="px-6 pt-20 pb-16 md:pt-32 md:pb-24 text-center max-w-5xl mx-auto flex flex-col items-center">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full border border-blue-500/20 bg-blue-500/10 text-blue-400 text-xs font-semibold mb-6 animate-pulse-slow">
          <Sparkles className="h-3.5 w-3.5" /> Next-Generation Language Intelligence
        </div>
        
        <h1 className="font-extrabold text-4xl md:text-6xl tracking-tight leading-none bg-clip-text text-transparent bg-gradient-to-b from-white via-slate-100 to-slate-400 mb-6 font-sans">
          Context-Aware Indian Language <br />
          <span className="bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-500">to Malayalam</span> AI Translation
        </h1>
        
        <p className="text-slate-400 max-w-2xl text-base md:text-lg mb-8 font-light light:text-slate-600">
          Supercharge your localized language pipelines. Translate Tamil, Telugu, Kannada, Hindi, English, and more into natural, context-aware Malayalam using local LLMs, Vector Datasets, and advanced prompt engineering.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
          <button 
            onClick={onGetStarted}
            className="w-full sm:w-auto px-8 py-4 rounded-xl bg-gradient-to-r from-blue-500 to-indigo-600 hover:scale-102 hover:shadow-lg hover:shadow-blue-500/15 text-white font-medium text-base transition-all flex items-center justify-center gap-2 group"
          >
            Start Translating Now <ArrowRight className="h-5 w-5 group-hover:translate-x-1 transition-transform" />
          </button>
          <a 
            href="#architecture"
            className="w-full sm:w-auto px-8 py-4 rounded-xl border border-white/10 hover:bg-white/5 text-slate-300 font-medium text-base transition-all text-center light:text-slate-700 light:border-slate-300 light:hover:bg-slate-200"
          >
            How it Works
          </a>
        </div>
      </section>

      {/* Feature Grid */}
      <section className="px-6 py-16 border-t border-white/5 light:border-slate-200">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-2xl md:text-3xl font-bold font-sans">Architected for Accuracy</h2>
            <p className="text-slate-400 text-sm mt-2 light:text-slate-500">Traditional translation fails at idioms and context. LinguaM redefines localization.</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feat, index) => (
              <div key={index} className="glass-panel glass-panel-hover p-6 rounded-2xl flex flex-col gap-4">
                <div className="h-12 w-12 rounded-xl bg-white/5 flex items-center justify-center border border-white/5">
                  {feat.icon}
                </div>
                <h3 className="font-semibold text-lg">{feat.title}</h3>
                <p className="text-slate-400 text-sm leading-relaxed light:text-slate-600">{feat.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Architecture Showcase */}
      <section id="architecture" className="px-6 py-16 border-t border-white/5 bg-white/[0.01] light:border-slate-200">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-2xl md:text-3xl font-bold font-sans">The Core AI Translation Pipeline</h2>
            <p className="text-slate-400 text-sm mt-2 light:text-slate-500">Every single request undergoes a 7-stage enrichment process for maximum cultural nuance.</p>
          </div>

          <div className="glass-panel p-8 rounded-3xl relative overflow-hidden">
            <div className="absolute top-0 right-0 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl -z-10" />
            
            <div className="grid grid-cols-1 md:grid-cols-7 gap-4 text-center">
              {[
                { step: "1", title: "Detect", desc: "Recognize source script & language" },
                { step: "2", title: "Embed", desc: "Vectorize query via local models" },
                { step: "3", title: "Retrieve", desc: "Pull rules & dictionary references" },
                { step: "4", title: "Prompt", desc: "Assemble context-injected template" },
                { step: "5", title: "Generate", desc: "Query local Ollama models" },
                { step: "6", title: "Score", desc: "Evaluate accuracy index" },
                { step: "7", title: "Archive", desc: "Save logs to Translation Memory" }
              ].map((s, idx) => (
                <div key={idx} className="flex flex-col items-center gap-2 p-3 bg-white/5 rounded-xl border border-white/5 light:bg-slate-200">
                  <span className="h-7 w-7 rounded-full bg-blue-600 text-white font-bold text-sm flex items-center justify-center">{s.step}</span>
                  <h4 className="font-semibold text-sm">{s.title}</h4>
                  <p className="text-[10px] text-slate-400 leading-tight light:text-slate-600">{s.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Supported Languages */}
      <section className="px-6 py-16 border-t border-white/5 light:border-slate-200">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-2xl md:text-3xl font-bold font-sans">Languages Mapped to Malayalam</h2>
            <p className="text-slate-400 text-sm mt-2 light:text-slate-500">Directly translates from major Indian scripts and English. Ready to integrate with more custom languages.</p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-7 gap-4">
            {supportedLanguages.map((lang, index) => (
              <div key={index} className="glass-panel p-4 rounded-2xl flex flex-col items-center justify-center gap-1.5 text-center hover:scale-105 transition-transform duration-200">
                <span className="font-bold text-lg text-blue-400">{lang.native}</span>
                <span className="text-xs text-slate-400 light:text-slate-600">{lang.name}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="px-6 py-16 border-t border-white/5 bg-white/[0.01] light:border-slate-200">
        <div className="max-w-3xl mx-auto">
          <h2 className="text-2xl md:text-3xl font-bold text-center mb-12 font-sans">Frequently Asked Questions</h2>
          
          <div className="flex flex-col gap-4">
            {faqs.map((faq, index) => (
              <div key={index} className="glass-panel rounded-2xl overflow-hidden border border-white/5">
                <button 
                  onClick={() => setActiveFaq(activeFaq === index ? null : index)}
                  className="w-full px-6 py-4 flex items-center justify-between text-left hover:bg-white/5 transition-colors"
                >
                  <span className="font-semibold text-sm md:text-base">{faq.q}</span>
                  <ChevronDown className={`h-5 w-5 text-slate-400 transition-transform ${activeFaq === index ? 'rotate-185' : ''}`} />
                </button>
                {activeFaq === index && (
                  <div className="px-6 pb-5 pt-2 text-sm text-slate-400 border-t border-white/5 leading-relaxed light:text-slate-600">
                    {faq.a}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="px-6 py-12 border-t border-white/5 text-center text-slate-500 text-xs light:border-slate-200">
        <p>© 2026 LinguaM AI RAG translation system. Engineered for complete local privacy and vernacular precision.</p>
      </footer>
    </div>
  );
}
