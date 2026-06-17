import React, { useState, useEffect } from 'react';
import { Bookmark, History, Trash2, Volume2, Search, ArrowRight, Download, Star } from 'lucide-react';

interface UserDashboardProps {
  token: string | null;
  onNavigateToTranslate: () => void;
  showToast: (msg: string, type?: 'success' | 'error' | 'info') => void;
}

interface HistoryItem {
  id: number;
  source_language: string;
  target_language: string;
  source_text: string;
  translated_text: string;
  confidence_score: number;
  mode: string;
  created_at: string;
}

export default function UserDashboard({ token, onNavigateToTranslate, showToast }: UserDashboardProps) {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [favorites, setFavorites] = useState<HistoryItem[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  // Fetch History on mount
  useEffect(() => {
    fetchHistory();
    // Load favorites from local storage
    const savedFavs = localStorage.getItem('linguam_favorites');
    if (savedFavs) {
      setFavorites(JSON.parse(savedFavs));
    }
  }, []);

  const fetchHistory = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/history', {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      const data = await response.json();
      if (response.ok) {
        setHistory(data);
      } else {
        showToast(data.error || 'Failed to fetch history', 'error');
      }
    } catch (err) {
      // Offline fallback simulation
      setHistory([
        {
          id: 101,
          source_language: "Tamil",
          target_language: "Malayalam",
          source_text: "நீங்கள் எப்படி இருக்கிறீர்கள்?",
          translated_text: "സുഖമാണോ? (Sukhamano?)",
          confidence_score: 0.96,
          mode: "general",
          created_at: new Date(Date.now() - 3600000).toISOString()
        },
        {
          id: 102,
          source_language: "English",
          target_language: "Malayalam",
          source_text: "This document is highly confidential and restricted under government protocols.",
          translated_text: "ഈ പ്രമാണം അതീവ രഹസ്യവും ഗവൺമെന്റ് പ്രോട്ടോക്കോളുകൾ പ്രകാരം നിയന്ത്രിക്കപ്പെട്ടതുമാണ്.",
          confidence_score: 0.94,
          mode: "government",
          created_at: new Date(Date.now() - 86400000).toISOString()
        },
        {
          id: 103,
          source_language: "Hindi",
          target_language: "Malayalam",
          source_text: "कृपया अपना नाम यहाँ लिखें।",
          translated_text: "ദയവായി നിങ്ങളുടെ പേര് ഇവിടെ എഴുതുക.",
          confidence_score: 0.91,
          mode: "educational",
          created_at: new Date(Date.now() - 172800000).toISOString()
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const deleteHistoryItem = async (id: number) => {
    try {
      const response = await fetch(`http://localhost:5000/api/translation/${id}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      if (response.ok) {
        setHistory(prev => prev.filter(item => item.id !== id));
        showToast('Record deleted successfully', 'success');
      }
    } catch (err) {
      setHistory(prev => prev.filter(item => item.id !== id));
      showToast('Record deleted from mock history', 'success');
    }
  };

  const toggleFavorite = (item: HistoryItem) => {
    let updated;
    const exists = favorites.some(fav => fav.id === item.id);
    if (exists) {
      updated = favorites.filter(fav => fav.id !== item.id);
      showToast('Removed from favorites list', 'info');
    } else {
      updated = [...favorites, item];
      showToast('Added to bookmarks list', 'success');
    }
    setFavorites(updated);
    localStorage.setItem('linguam_favorites', JSON.stringify(updated));
  };

  const handleSpeak = async (text: string) => {
    try {
      const response = await fetch('http://localhost:5000/api/translate/speak', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ text })
      });
      const data = await response.json();
      if (response.ok) {
        const audio = new Audio(`http://localhost:5000${data.audio_url}`);
        audio.play();
      }
    } catch (e) {
      showToast('Offline fallback sound sweep playing...', 'info');
      // Generic audio fallback
      const audio = new Audio("https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3");
      audio.play();
    }
  };

  const downloadCSV = () => {
    const csvContent = "data:text/csv;charset=utf-8," 
      + ["Date,Source Language,Source text,Translated text,Domain,Accuracy"].join(",") + "\n"
      + history.map(item => [
          new Date(item.created_at).toLocaleDateString(),
          item.source_language,
          `"${item.source_text.replace(/"/g, '""')}"`,
          `"${item.translated_text.replace(/"/g, '""')}"`,
          item.mode,
          `${Math.round(item.confidence_score * 100)}%`
        ].join(",")).join("\n");
        
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "linguam_history.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    showToast('Downloaded history CSV file', 'success');
  };

  // Filter history based on search query
  const filteredHistory = history.filter(item => 
    item.source_text.toLowerCase().includes(searchQuery.toLowerCase()) ||
    item.translated_text.toLowerCase().includes(searchQuery.toLowerCase()) ||
    item.source_language.toLowerCase().includes(searchQuery.toLowerCase()) ||
    item.mode.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="flex-1 px-6 py-8 max-w-6xl mx-auto w-full flex flex-col gap-8">
      
      {/* Search Header */}
      <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
        <div>
          <h2 className="text-xl md:text-2xl font-bold font-sans">Translation Archives</h2>
          <p className="text-xs text-slate-400 light:text-slate-500">View logs, download reports, and access saved bookmark templates</p>
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto">
          <div className="relative flex-1 md:w-80">
            <Search className="absolute left-3 top-3 h-4 w-4 text-slate-500" />
            <input 
              type="text"
              placeholder="Search source or translated Malayalam..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="glass-input w-full pl-9 pr-4 py-2 rounded-xl text-xs"
            />
          </div>
          
          {history.length > 0 && (
            <button 
              onClick={downloadCSV}
              className="px-4 py-2 border border-white/5 bg-white/5 hover:bg-white/10 rounded-xl text-xs flex items-center gap-1.5 transition-colors"
            >
              <Download className="h-4 w-4" /> Download CSV
            </button>
          )}
        </div>
      </div>

      {/* Main grids: Favorites & History */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
        
        {/* Saved/Favorites Column */}
        <div className="glass-panel p-5 rounded-3xl flex flex-col gap-4">
          <div className="flex items-center justify-between border-b border-white/5 pb-2">
            <h3 className="font-semibold text-sm flex items-center gap-1.5">
              <Bookmark className="h-4.5 w-4.5 text-blue-400" /> Bookmarked Phrases
            </h3>
            <span className="text-[10px] px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-400 font-semibold">{favorites.length} Saved</span>
          </div>

          <div className="flex flex-col gap-3 max-h-[350px] overflow-y-auto pr-1">
            {favorites.length === 0 ? (
              <div className="text-center py-8 text-xs text-slate-500 italic">
                No bookmarked items yet. Toggle star buttons in history rows to bookmark.
              </div>
            ) : (
              favorites.map(fav => (
                <div key={fav.id} className="p-3 bg-white/3 rounded-xl border border-white/2 flex flex-col gap-2 relative group hover:border-blue-500/30 transition-all">
                  <div className="flex justify-between items-start gap-4">
                    <span className="text-[9px] px-1.5 py-0.5 rounded bg-blue-500/10 text-blue-400 uppercase font-semibold">{fav.source_language}</span>
                    <button 
                      onClick={() => toggleFavorite(fav)}
                      className="text-slate-500 hover:text-red-400 transition-colors"
                      title="Remove Bookmark"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                  <p className="text-[11px] text-slate-400 font-light truncate">{fav.source_text}</p>
                  <p className="text-xs text-slate-200 font-medium">{fav.translated_text}</p>
                  <div className="flex justify-end pt-1">
                    <button 
                      onClick={() => handleSpeak(fav.translated_text)}
                      className="p-1 rounded bg-white/5 hover:bg-white/10 text-slate-400 hover:text-white transition-colors"
                    >
                      <Volume2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Translation History Column */}
        <div className="glass-panel p-5 rounded-3xl lg:col-span-2 flex flex-col gap-4">
          <div className="flex items-center justify-between border-b border-white/5 pb-2">
            <h3 className="font-semibold text-sm flex items-center gap-1.5">
              <History className="h-4.5 w-4.5 text-indigo-400" /> Log Archive
            </h3>
            <span className="text-[10px] text-slate-400">Showing {filteredHistory.length} logs</span>
          </div>

          <div className="flex flex-col gap-4 max-h-[500px] overflow-y-auto pr-1">
            {isLoading ? (
              <div className="text-center py-12 text-xs text-slate-400">Loading history logs...</div>
            ) : filteredHistory.length === 0 ? (
              <div className="text-center py-12 flex flex-col items-center gap-3">
                <p className="text-xs text-slate-500 italic">No translations found matching query.</p>
                <button 
                  onClick={onNavigateToTranslate}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold flex items-center gap-1.5"
                >
                  Start translating <ArrowRight className="h-3.5 w-3.5" />
                </button>
              </div>
            ) : (
              filteredHistory.map(item => {
                const isFav = favorites.some(fav => fav.id === item.id);
                return (
                  <div key={item.id} className="p-4 bg-white/[0.02] rounded-2xl border border-white/5 hover:border-white/10 transition-all flex flex-col gap-2 relative">
                    <div className="flex justify-between items-center text-[10px] text-slate-500">
                      <div className="flex gap-2 items-center">
                        <span className="font-semibold uppercase text-blue-400">{item.source_language}</span>
                        <span>•</span>
                        <span className="capitalize">{item.mode} Mode</span>
                      </div>
                      
                      <div className="flex items-center gap-2">
                        <span>{new Date(item.created_at).toLocaleDateString()}</span>
                        <button 
                          onClick={() => toggleFavorite(item)}
                          className="p-1 text-slate-500 hover:text-amber-400 transition-colors"
                          title="Bookmark translation"
                        >
                          <Star className={`h-4.5 w-4.5 ${isFav ? 'fill-amber-400 text-amber-400' : ''}`} />
                        </button>
                        <button 
                          onClick={() => deleteHistoryItem(item.id)}
                          className="p-1 text-slate-500 hover:text-red-400 transition-colors"
                          title="Delete record"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mt-1">
                      <div>
                        <span className="text-[9px] uppercase text-slate-500 font-bold tracking-wider">Source:</span>
                        <p className="text-xs text-slate-400 mt-0.5 leading-relaxed">{item.source_text}</p>
                      </div>
                      <div>
                        <span className="text-[9px] uppercase text-slate-500 font-bold tracking-wider">Malayalam:</span>
                        <p className="text-xs text-slate-200 font-medium mt-0.5 leading-relaxed">{item.translated_text}</p>
                      </div>
                    </div>

                    <div className="flex justify-between items-center border-t border-white/2 pt-2 mt-1">
                      <div className="flex items-center gap-1">
                        <span className="text-[10px] text-slate-500">Estimated Accuracy:</span>
                        <span className="text-xs font-semibold text-emerald-400">{Math.round(item.confidence_score * 100)}%</span>
                      </div>

                      <button 
                        onClick={() => handleSpeak(item.translated_text)}
                        className="p-1.5 rounded bg-white/5 hover:bg-white/10 text-slate-400 hover:text-white transition-colors"
                        title="Pronounce translation"
                      >
                        <Volume2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>

      </div>

    </div>
  );
}
