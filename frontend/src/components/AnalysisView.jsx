import React, { useEffect, useState, useRef } from 'react';
import { 
  Sparkles, 
  CheckCircle2, 
  AlertCircle, 
  Loader2, 
  ArrowRight, 
  FileText, 
  Layers, 
  Cpu, 
  Film,
  Zap,
  Activity
} from 'lucide-react';
import { getAnalysisStatus, createProgressWebSocket } from '../services/api';

const STAGES = [
  { id: 'metadata', label: '1. Metadata Probe', icon: FileText, desc: 'Video dimensions, framerate, codecs' },
  { id: 'audio_extract', label: '2. Audio Extraction', icon: Zap, desc: 'Demuxing high-res 16kHz audio track' },
  { id: 'transcription', label: '3. Whisper Speech AI', icon: Cpu, desc: 'faster-whisper small.en speech-to-text' },
  { id: 'scene_detect', label: '4. Scene Boundaries', icon: Layers, desc: 'PySceneDetect content transitions' },
  { id: 'frame_extract', label: '5. Frame Sampling', icon: Film, desc: 'OpenCV dynamic frame extraction' },
  { id: 'visual_analysis', label: '6. Audio & AI Vision', icon: Sparkles, desc: 'Librosa energy & Moondream 1.8B vision' },
  { id: 'highlight_rank', label: '7. Multi-Signal Scoring', icon: Activity, desc: 'Scoring fun, action, and suspense (0-100)' },
  { id: 'clip_select', label: '8. Clip Optimization', icon: Film, desc: 'Selecting best 5 clips & hook pacing' },
  { id: 'caption_gen', label: '9. Captions & Effects', icon: Sparkles, desc: 'Generating ASS subtitles & SFX cues' },
  { id: 'render', label: '10. 9:16 Video Render', icon: Film, desc: 'Vertical reframe & final MP4 export' },
];

export default function AnalysisView({ jobId, onComplete, onViewHighlights }) {
  const [statusData, setStatusData] = useState({
    status: 'running',
    stage: 'metadata',
    stage_progress: 0,
    overall_progress: 0,
    message: 'Starting analysis pipeline...',
    error: null,
    candidates_count: 0,
    rendered_clips_count: 0,
  });

  const [logs, setLogs] = useState([]);
  const logsEndRef = useRef(null);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);

  // Timer
  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  // WebSocket for live progress + polling fallback
  useEffect(() => {
    if (!jobId) return;

    let ws = null;
    let pollInterval = null;

    const handleUpdate = (data) => {
      if (!data) return;
      setStatusData((prev) => ({
        ...prev,
        ...data,
      }));

      if (data.message) {
        setLogs((prev) => {
          const timestamp = new Date().toLocaleTimeString();
          if (prev.length > 0 && prev[prev.length - 1].msg === data.message) return prev;
          return [...prev, { time: timestamp, msg: data.message }];
        });
      }

      if (data.status === 'completed') {
        if (onComplete) onComplete(jobId);
      }
    };

    // Attempt WebSocket
    try {
      ws = createProgressWebSocket(
        jobId,
        (msg) => handleUpdate(msg),
        (err) => console.log('WS fallback to polling', err)
      );
    } catch (e) {
      console.log('WS error, using polling', e);
    }

    // Polling fallback every 1.5 seconds
    pollInterval = setInterval(async () => {
      try {
        const res = await getAnalysisStatus(jobId);
        handleUpdate(res);
        if (res.status === 'completed' || res.status === 'failed') {
          clearInterval(pollInterval);
        }
      } catch (err) {
        console.error('Polling error', err);
      }
    }, 1500);

    return () => {
      if (ws) ws.close();
      if (pollInterval) clearInterval(pollInterval);
    };
  }, [jobId]);

  // Scroll logs to bottom
  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const isCompleted = statusData.status === 'completed' || statusData.overall_progress >= 100;
  const isFailed = statusData.status === 'failed';

  const formatTime = (secs) => {
    const m = Math.floor(secs / 60);
    const s = secs % 60;
    return `${m}:${s < 10 ? '0' : ''}${s}`;
  };

  // Find active stage index
  const activeStageIdx = STAGES.findIndex((s) => s.id === statusData.stage);

  return (
    <div className="max-w-6xl mx-auto py-8 px-4 sm:px-6">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-studio-800">
        <div>
          <div className="flex items-center gap-2">
            <span className="font-mono text-xs text-purple-400 uppercase tracking-wider">
              Job ID: {jobId}
            </span>
            <span className={`px-2 py-0.5 rounded text-[11px] font-semibold uppercase ${
              isCompleted ? 'bg-emerald-950 text-emerald-400 border border-emerald-800' :
              isFailed ? 'bg-red-950 text-red-400 border border-red-800' :
              'bg-purple-950 text-purple-300 border border-purple-800 animate-pulse'
            }`}>
              {statusData.status}
            </span>
          </div>
          <h2 className="text-2xl font-bold text-white mt-1">
            Autonomous Gameplay Analysis & Generation
          </h2>
        </div>

        {/* Action button if done */}
        {isCompleted && (
          <button
            onClick={() => onViewHighlights(jobId)}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-emerald-500 to-cyan-500 hover:from-emerald-400 hover:to-cyan-400 text-black font-bold shadow-lg shadow-emerald-900/30 transition animate-bounce"
          >
            <span>View 5 Top Highlights</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        )}
      </div>

      {/* Progress Cards Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 my-6">
        <div className="p-4 rounded-xl bg-studio-900 border border-studio-800">
          <p className="text-xs text-gray-400">Overall Progress</p>
          <p className="text-2xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400 font-mono mt-1">
            {Math.round(statusData.overall_progress)}%
          </p>
        </div>
        <div className="p-4 rounded-xl bg-studio-900 border border-studio-800">
          <p className="text-xs text-gray-400">Time Elapsed</p>
          <p className="text-2xl font-extrabold text-white font-mono mt-1">
            {formatTime(elapsedSeconds)}
          </p>
        </div>
        <div className="p-4 rounded-xl bg-studio-900 border border-studio-800">
          <p className="text-xs text-gray-400">Highlights Discovered</p>
          <p className="text-2xl font-extrabold text-amber-400 font-mono mt-1">
            {statusData.candidates_count}
          </p>
        </div>
        <div className="p-4 rounded-xl bg-studio-900 border border-studio-800">
          <p className="text-xs text-gray-400">Rendered Shorts</p>
          <p className="text-2xl font-extrabold text-emerald-400 font-mono mt-1">
            {statusData.rendered_clips_count} / 5
          </p>
        </div>
      </div>

      {/* Main Overall Progress Bar */}
      <div className="p-6 rounded-2xl bg-studio-900 border border-studio-800 mb-8">
        <div className="flex justify-between items-center text-sm font-semibold mb-2">
          <span className="text-gray-300 flex items-center gap-2">
            {!isCompleted && !isFailed && <Loader2 className="w-4 h-4 text-purple-400 animate-spin" />}
            {statusData.message}
          </span>
          <span className="text-purple-400 font-mono">{Math.round(statusData.overall_progress)}%</span>
        </div>
        <div className="w-full h-3 bg-studio-800 rounded-full overflow-hidden p-0.5 border border-studio-700">
          <div 
            className="h-full rounded-full bg-gradient-to-r from-purple-600 via-pink-500 to-cyan-400 transition-all duration-500 shadow-lg shadow-purple-600/40"
            style={{ width: `${statusData.overall_progress}%` }}
          />
        </div>
      </div>

      {/* 2-Column Layout: Pipeline Stages & Live Console */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Stages List */}
        <div className="p-6 rounded-2xl bg-studio-900 border border-studio-800">
          <h3 className="text-sm font-bold uppercase tracking-wider text-gray-400 mb-4 flex items-center gap-2">
            <Layers className="w-4 h-4 text-purple-400" />
            Pipeline Execution Stages
          </h3>

          <div className="space-y-3">
            {STAGES.map((stg, idx) => {
              const isPast = activeStageIdx > idx || isCompleted;
              const isCurrent = activeStageIdx === idx && !isCompleted;
              const Icon = stg.icon;

              return (
                <div
                  key={stg.id}
                  className={`flex items-start gap-3 p-3 rounded-xl border transition ${
                    isPast
                      ? 'bg-studio-850/60 border-studio-800 text-gray-400'
                      : isCurrent
                      ? 'bg-purple-950/40 border-purple-600/60 text-white shadow-lg shadow-purple-950/30'
                      : 'bg-studio-950/40 border-studio-850 text-gray-600'
                  }`}
                >
                  <div className={`mt-0.5 p-1.5 rounded-lg ${
                    isPast ? 'bg-emerald-950/60 text-emerald-400' :
                    isCurrent ? 'bg-purple-900/60 text-purple-300 animate-pulse' :
                    'bg-studio-800 text-gray-600'
                  }`}>
                    {isPast ? <CheckCircle2 className="w-4 h-4" /> : <Icon className="w-4 h-4" />}
                  </div>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-semibold truncate">{stg.label}</p>
                      {isCurrent && (
                        <span className="text-xs font-mono text-purple-400">
                          {Math.round(statusData.stage_progress || 0)}%
                        </span>
                      )}
                    </div>
                    <p className="text-xs opacity-70 mt-0.5">{stg.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Live Terminal Console Log */}
        <div className="p-6 rounded-2xl bg-studio-950 border border-studio-800 flex flex-col h-[520px]">
          <div className="flex items-center justify-between pb-3 border-b border-studio-800 mb-3">
            <h3 className="text-sm font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
              Live Studio Console Output
            </h3>
            <span className="text-[11px] font-mono text-gray-500">{logs.length} events logged</span>
          </div>

          <div className="flex-1 overflow-y-auto space-y-2 pr-2 font-mono text-xs text-gray-300">
            {logs.length === 0 && (
              <p className="text-gray-500 italic">Initializing AI pipeline workers...</p>
            )}
            {logs.map((log, i) => (
              <div key={i} className="flex items-start gap-2 leading-relaxed">
                <span className="text-gray-600 select-none">[{log.time}]</span>
                <span className="text-purple-400 font-semibold">&gt;</span>
                <span className="text-gray-200">{log.msg}</span>
              </div>
            ))}
            <div ref={logsEndRef} />
          </div>
        </div>
      </div>
    </div>
  );
}
