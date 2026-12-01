import React, { useState, useRef } from 'react';
import { 
  UploadCloud, 
  FileVideo, 
  Sparkles, 
  Clock, 
  CheckCircle, 
  AlertCircle,
  Play,
  Film,
  Zap,
  Volume2
} from 'lucide-react';
import { uploadVideo, startAnalysis } from '../services/api';

export default function UploadView({ onAnalysisStarted, recentJobs, onSelectJob }) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [errorMessage, setErrorMessage] = useState(null);
  const fileInputRef = useRef(null);

  // Quick settings
  const [maxClips, setMaxClips] = useState(5);
  const [clipDuration, setClipDuration] = useState(38);
  const [sfxEnabled, setSfxEnabled] = useState(true);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelected(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFileSelected(e.target.files[0]);
    }
  };

  const handleFileSelected = (file) => {
    setErrorMessage(null);
    const validExts = ['.mp4', '.mov', '.mkv', '.avi'];
    const ext = '.' + file.name.split('.').pop().toLowerCase();
    if (!validExts.includes(ext)) {
      setErrorMessage(`Unsupported file format "${ext}". Please upload an MP4, MOV, MKV, or AVI file.`);
      return;
    }
    setSelectedFile(file);
  };

  const handleStartProcess = async () => {
    if (!selectedFile) return;
    setUploading(true);
    setUploadProgress(0);
    setErrorMessage(null);

    try {
      // Step 1: Upload the file
      const uploadRes = await uploadVideo(selectedFile, (pct) => {
        setUploadProgress(pct);
      });

      // Step 2: Trigger the analysis pipeline
      const jobId = uploadRes.job_id;
      await startAnalysis(jobId);

      // Notify parent to transition to the live pipeline screen
      onAnalysisStarted(jobId, selectedFile.name);
    } catch (err) {
      setErrorMessage(err.message || 'Failed to process gameplay video');
    } finally {
      setUploading(false);
    }
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 MB';
    const mb = bytes / (1024 * 1024);
    if (mb > 1024) return `${(mb / 1024).toFixed(2)} GB`;
    return `${mb.toFixed(1)} MB`;
  };

  return (
    <div className="max-w-5xl mx-auto py-8 px-4 sm:px-6">
      {/* Hero Title */}
      <div className="text-center mb-8">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-900/40 border border-purple-700/50 text-purple-300 text-xs font-semibold uppercase tracking-wider mb-3">
          <Zap className="w-3.5 h-3.5 text-amber-400" />
          Autonomous GTA VI AI Highlight Studio
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-white">
          Turn Raw Gameplay Into Viral <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 via-pink-400 to-amber-300">YouTube Shorts</span>
        </h1>
        <p className="mt-2 text-sm sm:text-base text-gray-400 max-w-2xl mx-auto">
          AI detects funny NPC physics, action chases, shootouts, and suspenseful payoffs, 
          then crops to 9:16 vertical, adds animated captions, and mixes sound effects.
        </p>
      </div>

      {/* Upload Box */}
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => !uploading && fileInputRef.current?.click()}
        className={`relative border-2 border-dashed rounded-2xl p-8 sm:p-12 text-center cursor-pointer transition-all duration-300 ${
          dragActive
            ? 'border-purple-500 bg-purple-950/20 scale-[1.01] glow-purple'
            : 'border-studio-700 bg-studio-900/50 hover:border-purple-500/70 hover:bg-studio-900/80'
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".mp4,.mov,.mkv,.avi"
          onChange={handleFileChange}
          className="hidden"
          disabled={uploading}
        />

        <div className="flex flex-col items-center">
          <div className="h-16 w-16 rounded-2xl bg-studio-800 border border-studio-700 flex items-center justify-center mb-4 text-purple-400 group-hover:scale-110 transition shadow-inner">
            <UploadCloud className="w-8 h-8" />
          </div>

          <h3 className="text-lg font-semibold text-white mb-1">
            {selectedFile ? selectedFile.name : 'Drop your GTA 6 recording here'}
          </h3>
          <p className="text-xs sm:text-sm text-gray-400 max-w-md mb-4">
            Supports MP4, MOV, MKV, AVI. Up to 20 GB. Fast local GPU/CPU hardware acceleration.
          </p>

          <div className="flex flex-wrap items-center justify-center gap-2 text-[11px] text-gray-400 font-mono">
            <span className="px-2 py-0.5 rounded bg-studio-800 border border-studio-700">1080p / 4K</span>
            <span className="px-2 py-0.5 rounded bg-studio-800 border border-studio-700">Auto 9:16 Crop</span>
            <span className="px-2 py-0.5 rounded bg-studio-800 border border-studio-700">Word Captions</span>
            <span className="px-2 py-0.5 rounded bg-studio-800 border border-studio-700">Comedic / Action SFX</span>
          </div>
        </div>
      </div>

      {/* Error alert */}
      {errorMessage && (
        <div className="mt-4 p-4 rounded-xl bg-red-950/40 border border-red-800/60 text-red-300 text-sm flex items-center gap-3">
          <AlertCircle className="w-5 h-5 flex-shrink-0 text-red-400" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Selected File Details & Pipeline Controls */}
      {selectedFile && (
        <div className="mt-6 p-6 rounded-2xl bg-studio-900 border border-studio-800 shadow-xl">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-studio-800">
            <div className="flex items-center gap-3">
              <div className="p-3 bg-purple-950/60 border border-purple-800/50 rounded-xl text-purple-400">
                <FileVideo className="w-6 h-6" />
              </div>
              <div>
                <h4 className="font-semibold text-white text-sm sm:text-base break-all">
                  {selectedFile.name}
                </h4>
                <p className="text-xs text-gray-400">
                  Size: <span className="text-gray-200 font-mono">{formatFileSize(selectedFile.size)}</span>
                </p>
              </div>
            </div>

            <button
              onClick={() => setSelectedFile(null)}
              disabled={uploading}
              className="text-xs text-gray-400 hover:text-gray-200 self-start sm:self-auto"
            >
              Change Video
            </button>
          </div>

          {/* Preset Options */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 py-4 border-b border-studio-800 text-xs">
            <div>
              <label className="block text-gray-400 font-medium mb-1">Max Highlights</label>
              <select
                value={maxClips}
                onChange={(e) => setMaxClips(Number(e.target.value))}
                className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white"
                disabled={uploading}
              >
                <option value={3}>Top 3 Clips</option>
                <option value={5}>Top 5 Clips (Recommended)</option>
              </select>
            </div>

            <div>
              <label className="block text-gray-400 font-medium mb-1">Target Duration (Sec)</label>
              <input
                type="number"
                min="30"
                max="45"
                value={clipDuration}
                onChange={(e) => setClipDuration(Number(e.target.value))}
                className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white font-mono"
                disabled={uploading}
              />
            </div>

            <div>
              <label className="block text-gray-400 font-medium mb-1">Sound Effects Mix</label>
              <button
                type="button"
                onClick={() => setSfxEnabled(!sfxEnabled)}
                className={`w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg border font-medium transition ${
                  sfxEnabled 
                    ? 'bg-purple-950/60 border-purple-700 text-purple-300' 
                    : 'bg-studio-850 border-studio-700 text-gray-400'
                }`}
                disabled={uploading}
              >
                <Volume2 className="w-4 h-4" />
                <span>{sfxEnabled ? 'SFX Auto-Mix ON' : 'SFX Disabled'}</span>
              </button>
            </div>
          </div>

          {/* Upload Progress Bar */}
          {uploading && (
            <div className="py-4">
              <div className="flex justify-between text-xs text-gray-400 mb-1">
                <span>Uploading gameplay recording...</span>
                <span className="font-mono text-purple-400">{uploadProgress}%</span>
              </div>
              <div className="w-full h-2 bg-studio-800 rounded-full overflow-hidden">
                <div 
                  className="h-full bg-gradient-to-r from-purple-500 to-pink-500 transition-all duration-300"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
            </div>
          )}

          {/* Action Launch Button */}
          <div className="pt-4 flex justify-end">
            <button
              onClick={handleStartProcess}
              disabled={uploading}
              className="w-full sm:w-auto flex items-center justify-center gap-2.5 px-6 py-3 rounded-xl bg-gradient-to-r from-purple-600 via-pink-600 to-amber-500 hover:from-purple-500 hover:to-amber-400 text-white font-bold shadow-lg shadow-purple-900/30 hover:scale-[1.01] active:scale-[0.99] transition disabled:opacity-50"
            >
              <Sparkles className="w-5 h-5 text-amber-300 animate-spin" style={{ animationDuration: '3s' }} />
              <span>{uploading ? 'Processing Video...' : 'Analyze Gameplay & Generate Shorts'}</span>
            </button>
          </div>
        </div>
      )}

      {/* Recent Jobs Section */}
      {recentJobs && recentJobs.length > 0 && (
        <div className="mt-12">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-400">
              Previous Studio Sessions
            </h3>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {recentJobs.map((job) => (
              <div
                key={job.job_id}
                onClick={() => onSelectJob(job.job_id)}
                className="p-4 rounded-xl bg-studio-900/70 border border-studio-800 hover:border-purple-600/60 cursor-pointer transition flex items-center justify-between group"
              >
                <div className="min-w-0 pr-2">
                  <p className="text-sm font-semibold text-white truncate group-hover:text-purple-300 transition">
                    {job.filename || `Job ${job.job_id.slice(0, 8)}`}
                  </p>
                  <p className="text-xs text-gray-400 flex items-center gap-2 mt-1">
                    <span className={`inline-block w-2 h-2 rounded-full ${
                      job.status === 'completed' ? 'bg-emerald-400' :
                      job.status === 'running' ? 'bg-purple-400 animate-pulse' : 'bg-gray-500'
                    }`} />
                    <span className="capitalize">{job.status}</span>
                    <span>• {job.clips_count || 0} clips</span>
                  </p>
                </div>
                <Play className="w-4 h-4 text-gray-500 group-hover:text-purple-400 transition flex-shrink-0" />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
