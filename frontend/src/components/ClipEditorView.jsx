import React, { useEffect, useState } from 'react';
import { 
  Play, 
  Pause, 
  RotateCcw, 
  Scissors, 
  Sliders, 
  Volume2, 
  Type, 
  Music, 
  Sparkles, 
  Check, 
  Loader2,
  MoveHorizontal,
  Plus,
  Trash2,
  Tv
} from 'lucide-react';
import { 
  getClipForEditor, 
  updateClipEdit, 
  reRenderClip, 
  getVideoUrl, 
  getThumbnailUrl 
} from '../services/api';

const CAPTION_STYLES = [
  { id: 'viral_gaming', label: 'Viral Gaming', desc: 'Bold font, yellow keywords, heavy shadow' },
  { id: 'bold_meme', label: 'Bold Meme', desc: 'Huge yellow impact lettering, punchy' },
  { id: 'clean_minimal', label: 'Clean Minimal', desc: 'Crisp white typography, elegant' },
  { id: 'cinematic', label: 'Cinematic', desc: 'Letterbox subtle captions, story feel' },
];

const AVAILABLE_SFX = [
  { name: 'Bass Boom', file: 'bass_hit.wav', category: 'action' },
  { name: 'Comedic Boing', file: 'comedic_boing.wav', category: 'funny' },
  { name: 'Dramatic Hit', file: 'dramatic_hit.wav', category: 'suspense' },
  { name: 'Action Impact', file: 'impact.wav', category: 'action' },
  { name: 'Tense Whoosh', file: 'whoosh.wav', category: 'suspense' },
  { name: 'Glitch Sound', file: 'glitch.wav', category: 'unexpected' },
  { name: 'Pop Cue', file: 'pop.wav', category: 'funny' },
];

export default function ClipEditorView({ jobId, clipIndex, onSelectClipIndex }) {
  const [loading, setLoading] = useState(true);
  const [rendering, setRendering] = useState(false);
  const [candidate, setCandidate] = useState(null);
  const [editData, setEditData] = useState(null);
  const [rendered, setRendered] = useState(null);
  const [saveSuccess, setSaveSuccess] = useState(false);

  // Form states
  const [startTime, setStartTime] = useState(0);
  const [endTime, setEndTime] = useState(38);
  const [cropX, setCropX] = useState(0.5);
  const [captionStyle, setCaptionStyle] = useState('viral_gaming');
  const [sfxEnabled, setSfxEnabled] = useState(true);
  const [sfxVolume, setSfxVolume] = useState(0.4);
  const [audioVolume, setAudioVolume] = useState(1.0);
  const [soundEffects, setSoundEffects] = useState([]);
  const [captions, setCaptions] = useState([]);

  useEffect(() => {
    if (!jobId) return;
    loadClip(clipIndex);
  }, [jobId, clipIndex]);

  const loadClip = async (idx) => {
    setLoading(true);
    setSaveSuccess(false);
    try {
      const data = await getClipForEditor(jobId, idx);
      setCandidate(data.candidate || null);
      setRendered(data.rendered || null);

      if (data.edit) {
        setEditData(data.edit);
        setStartTime(data.edit.start_time);
        setEndTime(data.edit.end_time);
        setCropX(data.edit.crop_x ?? 0.5);
        setCaptionStyle(data.edit.caption_style || 'viral_gaming');
        setSfxEnabled(data.edit.sfx_enabled ?? true);
        setSfxVolume(data.edit.sfx_volume ?? 0.4);
        setAudioVolume(data.edit.original_audio_volume ?? 1.0);
        setSoundEffects(data.edit.sound_effects || []);
        setCaptions(data.edit.captions || []);
      } else if (data.candidate) {
        setStartTime(data.candidate.start_time);
        setEndTime(data.candidate.end_time);
      }
    } catch (err) {
      console.error('Error loading clip for editor', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveAndRerender = async () => {
    setRendering(true);
    setSaveSuccess(false);
    try {
      const updatedPayload = {
        candidate_id: candidate?.id || `clip_${clipIndex}`,
        start_time: Number(startTime),
        end_time: Number(endTime),
        crop_x: Number(cropX),
        caption_style: captionStyle,
        sfx_enabled: sfxEnabled,
        sfx_volume: Number(sfxVolume),
        original_audio_volume: Number(audioVolume),
        sound_effects: soundEffects,
        captions: captions,
      };

      // 1. Update edit metadata
      await updateClipEdit(jobId, clipIndex, updatedPayload);

      // 2. Trigger FFmpeg re-render of this clip
      const res = await reRenderClip(jobId, clipIndex);
      if (res.clip) {
        setRendered(res.clip);
      }
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err) {
      alert(`Re-render failed: ${err.message}`);
    } finally {
      setRendering(false);
    }
  };

  const addSoundEffect = (sfx) => {
    const trigger = Math.max(0.5, Math.min(endTime - startTime - 1, 2.0));
    const newEntry = {
      name: sfx.name,
      trigger_time: trigger,
      filepath: `assets/sound_effects/${sfx.file}`,
      volume: 0.8,
    };
    setSoundEffects([...soundEffects, newEntry]);
  };

  const removeSoundEffect = (idx) => {
    setSoundEffects(soundEffects.filter((_, i) => i !== idx));
  };

  const duration = Math.max(0, endTime - startTime);

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto py-16 text-center">
        <Loader2 className="w-8 h-8 text-purple-400 animate-spin mx-auto mb-3" />
        <p className="text-gray-400">Loading Clip Editor...</p>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6">
      {/* Top Clip Selector Tabs */}
      <div className="flex items-center justify-between pb-6 border-b border-studio-800">
        <div>
          <h2 className="text-2xl font-extrabold text-white flex items-center gap-2">
            <Sliders className="w-5 h-5 text-purple-400" />
            Shorts Studio & Clip Customizer
          </h2>
          <p className="text-xs sm:text-sm text-gray-400 mt-1">
            Fine-tune 9:16 vertical crop, caption styling, timing cuts, and comedic/action sound cues.
          </p>
        </div>

        {/* Clip # pills */}
        <div className="flex gap-1.5 bg-studio-900 p-1 rounded-xl border border-studio-800">
          {[0, 1, 2, 3, 4].map((idx) => (
            <button
              key={idx}
              onClick={() => onSelectClipIndex(idx)}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition ${
                clipIndex === idx
                  ? 'bg-purple-600 text-white shadow'
                  : 'text-gray-400 hover:text-white hover:bg-studio-800'
              }`}
            >
              Short #{idx + 1}
            </button>
          ))}
        </div>
      </div>

      {/* Editor Grid: 9:16 Video Player on Left, Control Panels on Right */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 my-8">
        {/* LEFT COLUMN: 9:16 Vertical Video Preview */}
        <div className="lg:col-span-5 flex flex-col items-center">
          <div className="w-full max-w-[340px] aspect-[9/16] bg-black rounded-3xl overflow-hidden border-2 border-studio-700 shadow-2xl relative flex flex-col justify-center items-center group">
            {rendered ? (
              <video
                key={rendered.output_path}
                controls
                playsInline
                className="w-full h-full object-cover"
                src={getVideoUrl(jobId, clipIndex)}
              />
            ) : (
              <div className="p-6 text-center">
                <Tv className="w-12 h-12 text-studio-600 mx-auto mb-3" />
                <p className="text-sm font-semibold text-gray-300">Vertical 9:16 Preview</p>
                <p className="text-xs text-gray-500 mt-1">
                  Click "Re-render" below to produce the vertical video with current settings.
                </p>
              </div>
            )}

            {/* Duration pill overlay */}
            <div className="absolute top-4 left-4 px-2.5 py-1 rounded-full bg-black/70 backdrop-blur border border-white/10 text-[11px] font-mono text-purple-300">
              {duration.toFixed(1)}s (9:16 1080x1920)
            </div>
          </div>

          {/* Quick Info Box */}
          <div className="w-full max-w-[340px] mt-4 p-4 rounded-xl bg-studio-900 border border-studio-800 text-xs">
            <div className="flex justify-between items-center text-gray-400">
              <span>Category</span>
              <span className="font-semibold text-purple-300 uppercase">{candidate?.category || 'Action'}</span>
            </div>
            <div className="flex justify-between items-center text-gray-400 mt-2">
              <span>AI Score</span>
              <span className="font-mono text-emerald-400 font-bold">{Math.round(candidate?.entertainment_score || 0)}/100</span>
            </div>
            <div className="flex justify-between items-center text-gray-400 mt-2">
              <span>Hook Reason</span>
              <span className="text-gray-300 truncate max-w-[180px]">{candidate?.hook_text}</span>
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN: Controls & Settings */}
        <div className="lg:col-span-7 space-y-6">
          {/* Section 1: Timing & Trim */}
          <div className="p-6 rounded-2xl bg-studio-900 border border-studio-800">
            <h3 className="text-sm font-bold uppercase tracking-wider text-gray-300 flex items-center gap-2 mb-4">
              <Scissors className="w-4 h-4 text-purple-400" />
              Clip Timing & Duration (30–45s Recommended)
            </h3>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">Start Time (Seconds)</label>
                <input
                  type="number"
                  step="0.5"
                  value={startTime}
                  onChange={(e) => setStartTime(Number(e.target.value))}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white font-mono text-sm"
                />
              </div>

              <div>
                <label className="block text-xs text-gray-400 mb-1">End Time (Seconds)</label>
                <input
                  type="number"
                  step="0.5"
                  value={endTime}
                  onChange={(e) => setEndTime(Number(e.target.value))}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white font-mono text-sm"
                />
              </div>
            </div>

            <div className="mt-3 flex items-center justify-between text-xs">
              <span className="text-gray-400">Resulting Clip Length:</span>
              <span className={`font-mono font-bold ${
                duration >= 30 && duration <= 45 ? 'text-emerald-400' : 'text-amber-400'
              }`}>
                {duration.toFixed(1)} seconds {duration >= 30 && duration <= 45 ? '(Optimal)' : '(Adjust to 30-45s)'}
              </span>
            </div>
          </div>

          {/* Section 2: 9:16 Crop Offset */}
          <div className="p-6 rounded-2xl bg-studio-900 border border-studio-800">
            <h3 className="text-sm font-bold uppercase tracking-wider text-gray-300 flex items-center gap-2 mb-3">
              <MoveHorizontal className="w-4 h-4 text-cyan-400" />
              9:16 Vertical Pan / Crop Position
            </h3>
            <p className="text-xs text-gray-400 mb-4">
              Slide horizontally to frame the protagonist, vehicle, or action in the center of the vertical crop.
            </p>

            <div className="flex items-center gap-4">
              <span className="text-xs font-mono text-gray-500">Left (0.0)</span>
              <input
                type="range"
                min="0"
                max="1"
                step="0.05"
                value={cropX}
                onChange={(e) => setCropX(Number(e.target.value))}
                className="flex-1 accent-cyan-400 cursor-pointer"
              />
              <span className="text-xs font-mono text-gray-500">Right (1.0)</span>
            </div>
            <p className="text-right text-xs font-mono text-cyan-400 mt-1">Offset: {cropX.toFixed(2)}</p>
          </div>

          {/* Section 3: Caption Style Preset */}
          <div className="p-6 rounded-2xl bg-studio-900 border border-studio-800">
            <h3 className="text-sm font-bold uppercase tracking-wider text-gray-300 flex items-center gap-2 mb-4">
              <Type className="w-4 h-4 text-amber-400" />
              Subtitle Typography & Animation Style
            </h3>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {CAPTION_STYLES.map((style) => (
                <button
                  key={style.id}
                  onClick={() => setCaptionStyle(style.id)}
                  className={`p-3 rounded-xl border text-left transition ${
                    captionStyle === style.id
                      ? 'bg-amber-950/40 border-amber-500/80 text-white shadow-md'
                      : 'bg-studio-850 border-studio-700 text-gray-400 hover:border-studio-600'
                  }`}
                >
                  <p className="text-xs font-bold text-white">{style.label}</p>
                  <p className="text-[11px] opacity-70 mt-0.5">{style.desc}</p>
                </button>
              ))}
            </div>
          </div>

          {/* Section 4: Sound Effects & Audio Balance */}
          <div className="p-6 rounded-2xl bg-studio-900 border border-studio-800">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold uppercase tracking-wider text-gray-300 flex items-center gap-2">
                <Music className="w-4 h-4 text-purple-400" />
                Sound Effects & Audio Mix
              </h3>
              <button
                onClick={() => setSfxEnabled(!sfxEnabled)}
                className={`px-3 py-1 rounded-lg text-xs font-bold border transition ${
                  sfxEnabled ? 'bg-purple-950 border-purple-600 text-purple-300' : 'bg-studio-850 border-studio-700 text-gray-500'
                }`}
              >
                {sfxEnabled ? 'SFX Enabled' : 'SFX Disabled'}
              </button>
            </div>

            {sfxEnabled && (
              <>
                {/* Volume Sliders */}
                <div className="grid grid-cols-2 gap-4 mb-4 text-xs">
                  <div>
                    <label className="text-gray-400 block mb-1">SFX Volume ({Math.round(sfxVolume * 100)}%)</label>
                    <input
                      type="range"
                      min="0.1"
                      max="1.0"
                      step="0.05"
                      value={sfxVolume}
                      onChange={(e) => setSfxVolume(Number(e.target.value))}
                      className="w-full accent-purple-500"
                    />
                  </div>
                  <div>
                    <label className="text-gray-400 block mb-1">Original Audio ({Math.round(audioVolume * 100)}%)</label>
                    <input
                      type="range"
                      min="0.1"
                      max="1.5"
                      step="0.05"
                      value={audioVolume}
                      onChange={(e) => setAudioVolume(Number(e.target.value))}
                      className="w-full accent-cyan-500"
                    />
                  </div>
                </div>

                {/* Active SFX list */}
                <div className="space-y-2 mb-4">
                  <p className="text-xs text-gray-400 font-medium">Triggered Sound Cues:</p>
                  {soundEffects.length === 0 ? (
                    <p className="text-xs text-gray-500 italic">No sound cues added to this clip.</p>
                  ) : (
                    soundEffects.map((sfx, i) => (
                      <div key={i} className="flex items-center justify-between p-2 rounded-lg bg-studio-850 border border-studio-700 text-xs">
                        <span className="text-purple-300 font-medium">{sfx.name}</span>
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-gray-400 text-[11px]">{sfx.trigger_time?.toFixed(1)}s cue</span>
                          <button
                            onClick={() => removeSoundEffect(i)}
                            className="p-1 text-red-400 hover:text-red-300"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </div>
                    ))
                  )}
                </div>

                {/* Add SFX presets */}
                <div className="pt-2 border-t border-studio-800">
                  <p className="text-[11px] text-gray-400 mb-2">Add Sound Cue:</p>
                  <div className="flex flex-wrap gap-1.5">
                    {AVAILABLE_SFX.map((sfx) => (
                      <button
                        key={sfx.name}
                        onClick={() => addSoundEffect(sfx)}
                        className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-studio-850 hover:bg-studio-800 border border-studio-700 text-[11px] text-gray-300 hover:text-white transition"
                      >
                        <Plus className="w-3 h-3 text-purple-400" />
                        <span>{sfx.name}</span>
                      </button>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>

          {/* Re-render Action Button */}
          <div className="pt-2 flex items-center justify-end gap-3">
            {saveSuccess && (
              <span className="flex items-center gap-1.5 text-xs text-emerald-400 font-semibold">
                <Check className="w-4 h-4" /> Clip Re-rendered Successfully!
              </span>
            )}
            <button
              onClick={handleSaveAndRerender}
              disabled={rendering}
              className="flex items-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-purple-600 via-pink-600 to-amber-500 hover:from-purple-500 hover:to-amber-400 text-white font-bold shadow-lg shadow-purple-900/40 transition disabled:opacity-50"
            >
              {rendering ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-amber-300" />
                  <span>Rendering 9:16 Video...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4 text-amber-300" />
                  <span>Apply Changes & Re-Render</span>
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
