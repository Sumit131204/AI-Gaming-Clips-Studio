import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import UploadView from './components/UploadView';
import AnalysisView from './components/AnalysisView';
import HighlightsView from './components/HighlightsView';
import ClipEditorView from './components/ClipEditorView';
import ExportView from './components/ExportView';
import SettingsModal from './components/SettingsModal';
import { fetchHealth, fetchGpuStatus, fetchOllamaStatus, listJobs } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('upload');
  const [currentJobId, setCurrentJobId] = useState(null);
  const [selectedClipIdx, setSelectedClipIdx] = useState(0);
  const [health, setHealth] = useState(null);
  const [gpuStatus, setGpuStatus] = useState(null);
  const [ollamaStatus, setOllamaStatus] = useState(null);
  const [recentJobs, setRecentJobs] = useState([]);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);

  // Poll hardware status on load and every 10 seconds
  useEffect(() => {
    loadHardwareStatus();
    loadJobs();
    const timer = setInterval(() => {
      loadHardwareStatus();
    }, 10000);
    return () => clearInterval(timer);
  }, []);

  const loadHardwareStatus = async () => {
    try {
      const h = await fetchHealth();
      setHealth(h);
      if (h.gpu_status) setGpuStatus(h.gpu_status);
      if (h.ollama_status) setOllamaStatus(h.ollama_status);
    } catch (e) {
      console.warn('Backend server connecting...', e);
    }
  };

  const loadJobs = async () => {
    try {
      const jobs = await listJobs();
      setRecentJobs(jobs || []);
    } catch (e) {
      // server starting up
    }
  };

  const handleAnalysisStarted = (jobId, filename) => {
    setCurrentJobId(jobId);
    setActiveTab('analysis');
    loadJobs();
  };

  const handleAnalysisCompleted = (jobId) => {
    setCurrentJobId(jobId);
    loadJobs();
  };

  const handleViewHighlights = (jobId) => {
    setCurrentJobId(jobId);
    setActiveTab('highlights');
  };

  const handleEditClip = (jobId, clipIdx) => {
    setCurrentJobId(jobId);
    setSelectedClipIdx(clipIdx);
    setActiveTab('editor');
  };

  const handleGoToExport = (jobId) => {
    setCurrentJobId(jobId);
    setActiveTab('export');
  };

  const handleSelectRecentJob = (jobId) => {
    setCurrentJobId(jobId);
    setActiveTab('highlights');
  };

  return (
    <div className="min-h-screen bg-studio-950 text-gray-100 flex flex-col selection:bg-purple-600 selection:text-white">
      {/* Persistent Navigation & Hardware Monitor */}
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        health={health}
        gpuStatus={gpuStatus}
        ollamaStatus={ollamaStatus}
        onOpenSettings={() => setIsSettingsOpen(true)}
        currentJob={currentJobId}
      />

      {/* Main View Router */}
      <main className="flex-1">
        {activeTab === 'upload' && (
          <UploadView
            onAnalysisStarted={handleAnalysisStarted}
            recentJobs={recentJobs}
            onSelectJob={handleSelectRecentJob}
          />
        )}

        {activeTab === 'analysis' && (
          <AnalysisView
            jobId={currentJobId}
            onComplete={handleAnalysisCompleted}
            onViewHighlights={handleViewHighlights}
          />
        )}

        {activeTab === 'highlights' && (
          <HighlightsView
            jobId={currentJobId}
            onEditClip={handleEditClip}
            onGoToExport={handleGoToExport}
          />
        )}

        {activeTab === 'editor' && (
          <ClipEditorView
            jobId={currentJobId}
            clipIndex={selectedClipIdx}
            onSelectClipIndex={(idx) => setSelectedClipIdx(idx)}
          />
        )}

        {activeTab === 'export' && (
          <ExportView
            jobId={currentJobId}
            onEditClip={handleEditClip}
          />
        )}
      </main>

      {/* Settings Modal */}
      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
      />

      {/* Footer */}
      <footer className="border-t border-studio-850 py-4 text-center text-xs text-gray-500 font-mono">
        AI Gaming Clips Studio • Local Autonomous Video Pipeline • Powered by Faster-Whisper, Moondream 1.8B & FFmpeg
      </footer>
    </div>
  );
}
