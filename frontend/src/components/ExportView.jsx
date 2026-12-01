import React, { useEffect, useState } from 'react';
import { 
  Download, 
  Folder, 
  Copy, 
  Check, 
  Share2, 
  Film, 
  Sparkles, 
  Play, 
  Tv, 
  Scissors,
  CheckCircle2,
  ExternalLink
} from 'lucide-react';
import { getRenderedClips, getVideoUrl, getDownloadUrl, openFolder } from '../services/api';

export default function ExportView({ jobId, onEditClip }) {
  const [loading, setLoading] = useState(true);
  const [clips, setClips] = useState([]);
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [copiedField, setCopiedField] = useState(null);
  const [folderNotice, setFolderNotice] = useState(null);

  useEffect(() => {
    if (!jobId) return;
    loadClips();
  }, [jobId]);

  const loadClips = async () => {
    setLoading(true);
    try {
      const data = await getRenderedClips(jobId);
      setClips(data || []);
    } catch (err) {
      console.error('Error fetching rendered clips', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = (text, fieldName) => {
    navigator.clipboard.writeText(text);
    setCopiedField(fieldName);
    setTimeout(() => setCopiedField(null), 2500);
  };

  const handleOpenFolder = async () => {
    try {
      const res = await openFolder(jobId);
      setFolderNotice('Opened folder in Windows Explorer');
      setTimeout(() => setFolderNotice(null), 3000);
    } catch (err) {
      setFolderNotice(err.message || 'Could not open folder');
    }
  };

  const currentClip = clips[selectedIdx];

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto py-16 text-center">
        <Sparkles className="w-8 h-8 text-purple-400 animate-spin mx-auto mb-3" />
        <p className="text-gray-400">Loading Rendered YouTube Shorts...</p>
      </div>
    );
  }

  if (clips.length === 0) {
    return (
      <div className="max-w-4xl mx-auto py-16 text-center">
        <Film className="w-12 h-12 text-studio-600 mx-auto mb-3" />
        <h3 className="text-xl font-bold text-white">No Rendered Shorts Available</h3>
        <p className="text-gray-400 text-sm mt-1">
          Complete an analysis run first to render high-energy 9:16 vertical Shorts.
        </p>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-studio-800">
        <div>
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5 text-emerald-400" />
            <h2 className="text-2xl font-extrabold text-white">
              Export Center & YouTube Shorts Packager
            </h2>
          </div>
          <p className="text-xs sm:text-sm text-gray-400 mt-1">
            5 ready-to-publish vertical (1080x1920) clips with AI-generated titles, tags, and pinned comments.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleOpenFolder}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-studio-850 hover:bg-studio-800 border border-studio-700 text-white text-xs font-semibold transition"
          >
            <Folder className="w-4 h-4 text-purple-400" />
            <span>Open Output Folder</span>
          </button>
        </div>
      </div>

      {folderNotice && (
        <div className="mt-4 p-3 rounded-xl bg-purple-950/40 border border-purple-800/60 text-purple-300 text-xs">
          {folderNotice}
        </div>
      )}

      {/* Grid: Player & Selector on Left, SEO Package on Right */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 my-8">
        {/* Left: 9:16 Video Player & Clip Switcher */}
        <div className="lg:col-span-5 flex flex-col items-center">
          {/* Vertical Video Frame */}
          <div className="w-full max-w-[340px] aspect-[9/16] bg-black rounded-3xl overflow-hidden border-2 border-purple-500/50 shadow-2xl relative glow-purple">
            <video
              key={currentClip?.output_path}
              controls
              autoPlay
              loop
              playsInline
              className="w-full h-full object-cover"
              src={getVideoUrl(jobId, selectedIdx)}
            />
          </div>

          {/* Action Row */}
          <div className="w-full max-w-[340px] mt-4 flex gap-2">
            <a
              href={getDownloadUrl(jobId, selectedIdx)}
              download={`GTA6_Short_${selectedIdx + 1}.mp4`}
              className="flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-bold text-xs shadow-lg shadow-emerald-900/30 transition"
            >
              <Download className="w-4 h-4" />
              <span>Download MP4</span>
            </a>

            <button
              onClick={() => onEditClip(jobId, selectedIdx)}
              className="p-2.5 rounded-xl bg-studio-850 hover:bg-studio-800 border border-studio-700 text-gray-300 hover:text-white transition"
              title="Edit in Studio"
            >
              <Scissors className="w-4 h-4" />
            </button>
          </div>

          {/* Horizontal clip selector thumbnails */}
          <div className="w-full max-w-[340px] mt-6 flex gap-2 overflow-x-auto pb-2">
            {clips.map((clip, i) => (
              <button
                key={clip.id}
                onClick={() => setSelectedIdx(i)}
                className={`flex-shrink-0 w-16 p-1 rounded-xl border text-center transition ${
                  selectedIdx === i
                    ? 'border-purple-500 bg-purple-950/40 text-purple-300'
                    : 'border-studio-800 bg-studio-900 text-gray-400 hover:border-studio-700'
                }`}
              >
                <div className="aspect-[9/16] bg-studio-950 rounded-lg overflow-hidden mb-1 flex items-center justify-center text-[10px] font-mono">
                  #{i + 1}
                </div>
                <span className="text-[10px] font-bold block">{clip.duration?.toFixed(0)}s</span>
              </button>
            ))}
          </div>
        </div>

        {/* Right: YouTube Shorts SEO Package */}
        <div className="lg:col-span-7 space-y-6">
          <div className="p-6 rounded-2xl bg-studio-900 border border-studio-800">
            <div className="flex items-center justify-between pb-3 border-b border-studio-800 mb-4">
              <h3 className="text-sm font-bold uppercase tracking-wider text-white flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-amber-400" />
                Short #{selectedIdx + 1} YouTube Metadata Package
              </h3>
              <span className="text-xs font-mono text-gray-400">
                {currentClip?.file_size_mb} MB • {currentClip?.duration?.toFixed(1)}s
              </span>
            </div>

            {/* Title */}
            <div className="mb-4">
              <div className="flex justify-between items-center text-xs font-semibold text-gray-300 mb-1.5">
                <span>Video Title</span>
                <button
                  onClick={() => handleCopy(currentClip?.title_suggestion || '', 'title')}
                  className="flex items-center gap-1 text-purple-400 hover:text-purple-300 transition"
                >
                  {copiedField === 'title' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  <span>{copiedField === 'title' ? 'Copied!' : 'Copy Title'}</span>
                </button>
              </div>
              <div className="p-3 rounded-xl bg-studio-850 border border-studio-700 text-sm font-semibold text-white">
                {currentClip?.title_suggestion}
              </div>
            </div>

            {/* Description */}
            <div className="mb-4">
              <div className="flex justify-between items-center text-xs font-semibold text-gray-300 mb-1.5">
                <span>Description & Call-to-Action</span>
                <button
                  onClick={() => handleCopy(currentClip?.description_suggestion || '', 'desc')}
                  className="flex items-center gap-1 text-purple-400 hover:text-purple-300 transition"
                >
                  {copiedField === 'desc' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  <span>{copiedField === 'desc' ? 'Copied!' : 'Copy Description'}</span>
                </button>
              </div>
              <div className="p-3 rounded-xl bg-studio-850 border border-studio-700 text-xs text-gray-300 leading-relaxed">
                {currentClip?.description_suggestion}
              </div>
            </div>

            {/* Hashtags */}
            <div className="mb-4">
              <div className="flex justify-between items-center text-xs font-semibold text-gray-300 mb-1.5">
                <span>Viral Hashtags</span>
                <button
                  onClick={() => handleCopy((currentClip?.hashtags || []).join(' '), 'tags')}
                  className="flex items-center gap-1 text-purple-400 hover:text-purple-300 transition"
                >
                  {copiedField === 'tags' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  <span>{copiedField === 'tags' ? 'Copied!' : 'Copy Tags'}</span>
                </button>
              </div>
              <div className="flex flex-wrap gap-1.5 p-3 rounded-xl bg-studio-850 border border-studio-700">
                {(currentClip?.hashtags || []).map((tag, i) => (
                  <span key={i} className="px-2 py-0.5 rounded-md bg-purple-950/60 border border-purple-800 text-purple-300 text-xs font-mono font-medium">
                    {tag}
                  </span>
                ))}
              </div>
            </div>

            {/* Pinned Comment */}
            <div>
              <div className="flex justify-between items-center text-xs font-semibold text-gray-300 mb-1.5">
                <span>Engagement Pinned Comment</span>
                <button
                  onClick={() => handleCopy(currentClip?.pinned_comment || '', 'comment')}
                  className="flex items-center gap-1 text-purple-400 hover:text-purple-300 transition"
                >
                  {copiedField === 'comment' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  <span>{copiedField === 'comment' ? 'Copied!' : 'Copy Comment'}</span>
                </button>
              </div>
              <div className="p-3 rounded-xl bg-studio-850 border border-studio-700 text-xs text-gray-300">
                {currentClip?.pinned_comment}
              </div>
            </div>
          </div>

          {/* Quick YouTube Upload Checklist */}
          <div className="p-6 rounded-2xl bg-studio-950 border border-studio-800">
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-3 flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-cyan-400" />
              Creator Release Checklist
            </h4>
            <ul className="space-y-2 text-xs text-gray-400">
              <li className="flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                <span>Format: 1080x1920 (9:16 Aspect Ratio) H.264 / AAC High Profile</span>
              </li>
              <li className="flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                <span>Duration: 30-45s (Under 60 seconds limit for YouTube Shorts)</span>
              </li>
              <li className="flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                <span>Burned-in styled subtitles for silent mobile viewers</span>
              </li>
              <li className="flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                <span>Impact & funny sound cues mixed for max retention</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
