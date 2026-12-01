import React from 'react';
import { 
  Tv, 
  Cpu, 
  Eye, 
  Mic, 
  HardDrive, 
  Settings as SettingsIcon, 
  Film, 
  Sliders, 
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  XCircle
} from 'lucide-react';

export default function Header({ 
  activeTab, 
  setActiveTab, 
  health, 
  gpuStatus, 
  ollamaStatus, 
  onOpenSettings,
  currentJob 
}) {
  const getGpuBadge = () => {
    if (!gpuStatus) return { label: 'GPU: Checking', color: 'text-gray-400 bg-gray-800' };
    const used = gpuStatus.used_vram_mb || 0;
    const total = gpuStatus.total_vram_mb || 4096;
    const isOk = used < 3500;
    return {
      label: `GPU: ${used}/${total} MB`,
      sub: gpuStatus.gpu_name?.replace('NVIDIA GeForce ', '') || 'RTX 3050',
      color: isOk ? 'text-emerald-400 bg-emerald-950/40 border-emerald-800/50' : 'text-amber-400 bg-amber-950/40 border-amber-800/50'
    };
  };

  const gpu = getGpuBadge();

  return (
    <header className="border-b border-studio-800 bg-studio-900/80 backdrop-blur sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Top bar with Branding & Hardware Status */}
        <div className="flex items-center justify-between h-16 border-b border-studio-800/60">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-purple-600 via-pink-600 to-amber-500 p-0.5 shadow-lg shadow-purple-900/30">
              <div className="h-full w-full bg-studio-950 rounded-[10px] flex items-center justify-center">
                <Film className="w-5 h-5 text-purple-400" />
              </div>
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-extrabold text-lg tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-purple-400 via-pink-300 to-amber-300">
                  AI GAMING CLIPS STUDIO
                </span>
                <span className="text-[10px] font-mono px-1.5 py-0.5 bg-purple-950/80 text-purple-300 border border-purple-700/50 rounded">
                  GTA VI ED.
                </span>
              </div>
              <p className="text-xs text-gray-400">Autonomous Highlight & Shorts Creator</p>
            </div>
          </div>

          {/* Real-time Hardware & Model Health Pills */}
          <div className="hidden md:flex items-center gap-2.5">
            {/* GPU / VRAM Meter */}
            <div className={`flex items-center gap-2 px-3 py-1 rounded-lg border text-xs font-mono ${gpu.color}`}>
              <Cpu className="w-3.5 h-3.5" />
              <div>
                <span className="font-medium">{gpu.label}</span>
                <span className="text-[10px] opacity-70 ml-1.5">({gpu.sub})</span>
              </div>
            </div>

            {/* Moondream 1.8B Ollama */}
            <div className={`flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-xs font-mono ${
              ollamaStatus?.has_moondream 
                ? 'text-cyan-400 bg-cyan-950/40 border-cyan-800/50' 
                : 'text-amber-400 bg-amber-950/40 border-amber-800/50'
            }`}>
              <Eye className="w-3.5 h-3.5" />
              <span>Moondream 1.8B:</span>
              {ollamaStatus?.has_moondream ? (
                <span className="text-emerald-400 font-semibold">READY</span>
              ) : (
                <span className="text-amber-400 font-semibold">CPU HEURISTIC</span>
              )}
            </div>

            {/* Whisper Small.en */}
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-studio-700 bg-studio-850 text-xs font-mono text-purple-300">
              <Mic className="w-3.5 h-3.5" />
              <span>Whisper:</span>
              <span className="text-purple-400 font-semibold">small.en</span>
            </div>

            {/* Disk Space */}
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-studio-700 bg-studio-850 text-xs font-mono text-gray-300">
              <HardDrive className="w-3.5 h-3.5" />
              <span>{health?.disk_free_gb ?? '--'} GB Free</span>
            </div>

            {/* Settings Button */}
            <button
              onClick={onOpenSettings}
              className="p-1.5 rounded-lg border border-studio-700 bg-studio-850 text-gray-400 hover:text-white hover:border-purple-600 transition"
              title="Settings & Hardware Options"
            >
              <SettingsIcon className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="flex space-x-1 sm:space-x-4 py-2 overflow-x-auto">
          {[
            { id: 'upload', label: 'Upload & Video', icon: Tv },
            { id: 'analysis', label: 'AI Pipeline', icon: Sparkles, badge: currentJob ? 'Active' : null },
            { id: 'highlights', label: 'Top Highlights', icon: Film },
            { id: 'editor', label: 'Shorts Studio', icon: Sliders },
            { id: 'export', label: 'Export & SEO', icon: CheckCircle2 },
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-3.5 py-2 rounded-lg text-sm font-medium transition whitespace-nowrap ${
                  isActive
                    ? 'bg-purple-600/20 text-purple-300 border border-purple-500/50 shadow-sm'
                    : 'text-gray-400 hover:text-gray-200 hover:bg-studio-850'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-purple-400' : 'text-gray-500'}`} />
                <span>{tab.label}</span>
                {tab.badge && (
                  <span className="ml-1 text-[10px] px-1.5 py-0.2 bg-purple-600 text-white rounded-full animate-pulse">
                    {tab.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
