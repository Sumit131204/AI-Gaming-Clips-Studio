import React, { useEffect, useState } from 'react';
import { 
  Trophy, 
  Sparkles, 
  Clock, 
  Flame, 
  Smile, 
  Zap, 
  Eye, 
  Volume2, 
  Scissors, 
  ArrowRight,
  TrendingUp,
  AlertTriangle
} from 'lucide-react';
import { getClips, getThumbnailUrl } from '../services/api';

const CATEGORY_STYLES = {
  action: {
    bg: 'bg-rose-950/50 border-rose-800/60 text-rose-300',
    icon: Flame,
    badge: 'ACTION MOMENT',
    color: '#f43f5e'
  },
  funny: {
    bg: 'bg-amber-950/50 border-amber-800/60 text-amber-300',
    icon: Smile,
    badge: 'FUNNY / NPC FAIL',
    color: '#f59e0b'
  },
  unexpected: {
    bg: 'bg-purple-950/50 border-purple-800/60 text-purple-300',
    icon: Zap,
    badge: 'UNEXPECTED SURPRISE',
    color: '#a855f7'
  },
  suspense: {
    bg: 'bg-cyan-950/50 border-cyan-800/60 text-cyan-300',
    icon: Eye,
    badge: 'SUSPENSE & PAYOFF',
    color: '#06b6d4'
  },
  cinematic: {
    bg: 'bg-emerald-950/50 border-emerald-800/60 text-emerald-300',
    icon: Sparkles,
    badge: 'CINEMATIC OPEN WORLD',
    color: '#10b981'
  },
};

export default function HighlightsView({ jobId, onEditClip, onGoToExport }) {
  const [loading, setLoading] = useState(true);
  const [candidates, setCandidates] = useState([]);
  const [selectedClips, setSelectedClips] = useState([]);
  const [renderedClips, setRenderedClips] = useState([]);

  useEffect(() => {
    if (!jobId) return;
    loadData();
  }, [jobId]);

  const loadData = async () => {
    setLoading(true);
    try {
      const data = await getClips(jobId);
      setCandidates(data.candidates || []);
      setSelectedClips(data.selected_clips || []);
      setRenderedClips(data.rendered_clips || []);
    } catch (err) {
      console.error('Error fetching highlights', err);
    } finally {
      setLoading(false);
    }
  };

  const formatTimestamp = (seconds) => {
    const m = Math.floor(seconds / 60);
    const s = Math.floor(seconds % 60);
    return `${m}:${s < 10 ? '0' : ''}${s}`;
  };

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto py-16 text-center">
        <Sparkles className="w-10 h-10 text-purple-400 animate-spin mx-auto mb-4" />
        <h3 className="text-xl font-bold text-white">Analyzing Top Moments...</h3>
        <p className="text-gray-400 text-sm mt-1">Ranking highlights by entertainment score & category diversity</p>
      </div>
    );
  }

  // Candidates sorted by rank/score
  const displayClips = candidates.slice(0, 5);

  return (
    <div className="max-w-6xl mx-auto py-8 px-4 sm:px-6">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-studio-800">
        <div>
          <div className="flex items-center gap-2">
            <Trophy className="w-5 h-5 text-amber-400" />
            <h2 className="text-2xl font-extrabold text-white">
              Selected Top Highlights ({displayClips.length})
            </h2>
          </div>
          <p className="text-sm text-gray-400 mt-1">
            Autonomous AI scoring based on Librosa audio energy, Whisper dialogue, OpenCV motion, and Moondream visual cues.
          </p>
        </div>

        {renderedClips.length > 0 && (
          <button
            onClick={() => onGoToExport(jobId)}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white font-bold shadow-lg shadow-purple-900/30 transition self-start sm:self-auto"
          >
            <span>Proceed to Export & SEO</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        )}
      </div>

      {displayClips.length === 0 ? (
        <div className="p-12 text-center rounded-2xl bg-studio-900 border border-studio-800 my-8">
          <AlertTriangle className="w-8 h-8 text-amber-400 mx-auto mb-3" />
          <h4 className="text-lg font-bold text-white">No highlights found yet</h4>
          <p className="text-sm text-gray-400 mt-1">
            Run an analysis job from the "Upload & Video" tab to identify entertaining moments.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 my-8">
          {displayClips.map((candidate, idx) => {
            const cat = CATEGORY_STYLES[candidate.category] || CATEGORY_STYLES.action;
            const CatIcon = cat.icon;
            const score = Math.round(candidate.entertainment_score || 0);

            return (
              <div
                key={candidate.id}
                className="rounded-2xl bg-studio-900 border border-studio-800 hover:border-purple-600/60 overflow-hidden flex flex-col transition group shadow-xl"
              >
                {/* Thumbnail / Header Preview */}
                <div className="relative aspect-video bg-studio-950 flex items-center justify-center overflow-hidden border-b border-studio-800">
                  <img
                    src={getThumbnailUrl(jobId, idx)}
                    alt={candidate.description}
                    onError={(e) => {
                      e.target.style.display = 'none';
                    }}
                    className="w-full h-full object-cover group-hover:scale-105 transition duration-500"
                  />
                  
                  {/* Rank Badge */}
                  <div className="absolute top-3 left-3 flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-black/80 backdrop-blur border border-white/10 text-white text-xs font-bold">
                    <Trophy className="w-3.5 h-3.5 text-amber-400" />
                    <span>#{idx + 1}</span>
                  </div>

                  {/* Score Pill */}
                  <div className="absolute top-3 right-3 px-2.5 py-1 rounded-lg bg-studio-950/90 backdrop-blur border border-purple-500/50 text-purple-300 font-mono text-xs font-bold flex items-center gap-1">
                    <TrendingUp className="w-3.5 h-3.5 text-emerald-400" />
                    <span>{score}/100</span>
                  </div>

                  {/* Duration overlay */}
                  <div className="absolute bottom-3 right-3 px-2 py-0.5 rounded bg-black/80 text-[11px] font-mono text-gray-200 flex items-center gap-1">
                    <Clock className="w-3 h-3 text-gray-400" />
                    <span>{formatTimestamp(candidate.start_time)} - {formatTimestamp(candidate.end_time)}</span>
                    <span className="text-gray-400">({Math.round(candidate.end_time - candidate.start_time)}s)</span>
                  </div>
                </div>

                {/* Content */}
                <div className="p-5 flex-1 flex flex-col justify-between">
                  <div>
                    {/* Category */}
                    <div className="flex items-center justify-between mb-2.5">
                      <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${cat.bg}`}>
                        <CatIcon className="w-3.5 h-3.5" />
                        <span>{cat.badge}</span>
                      </span>
                    </div>

                    {/* Hook Text */}
                    <h4 className="font-bold text-white text-base group-hover:text-purple-300 transition line-clamp-1">
                      {candidate.hook_text || `GTA 6 Highlight #${idx + 1}`}
                    </h4>

                    {/* AI Reasoning */}
                    <p className="text-xs text-gray-400 mt-2 line-clamp-2 leading-relaxed">
                      {candidate.reason_for_selection || candidate.description}
                    </p>
                  </div>

                  {/* Signals breakdown meters */}
                  <div className="mt-4 pt-3 border-t border-studio-800 space-y-1.5 text-[11px]">
                    <div className="flex justify-between items-center text-gray-400">
                      <span className="flex items-center gap-1">
                        <Flame className="w-3 h-3 text-rose-400" /> Action Intensity
                      </span>
                      <span className="font-mono text-gray-200">{Math.round(candidate.action_intensity || score)}%</span>
                    </div>
                    <div className="w-full h-1 bg-studio-800 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-rose-500 rounded-full" 
                        style={{ width: `${candidate.action_intensity || score}%` }} 
                      />
                    </div>

                    <div className="flex justify-between items-center text-gray-400 pt-1">
                      <span className="flex items-center gap-1">
                        <Volume2 className="w-3 h-3 text-cyan-400" /> Audio Spike
                      </span>
                      <span className="font-mono text-gray-200">{Math.round(candidate.audio_score || 75)}%</span>
                    </div>
                    <div className="w-full h-1 bg-studio-800 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-cyan-500 rounded-full" 
                        style={{ width: `${candidate.audio_score || 75}%` }} 
                      />
                    </div>
                  </div>

                  {/* Action Button */}
                  <button
                    onClick={() => onEditClip(jobId, idx)}
                    className="mt-5 w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-studio-800 hover:bg-purple-600 text-white text-xs font-bold transition group-hover:bg-purple-600"
                  >
                    <Scissors className="w-3.5 h-3.5" />
                    <span>Open in Shorts Studio</span>
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
