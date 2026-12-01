import React, { useEffect, useState } from 'react';
import { 
  X, 
  Cpu, 
  Eye, 
  Mic, 
  Sliders, 
  Check, 
  Save, 
  AlertTriangle,
  HardDrive
} from 'lucide-react';
import { fetchSettings, updateSettings } from '../services/api';

export default function SettingsModal({ isOpen, onClose }) {
  const [loading, setLoading] = useState(true);
  const [saved, setSaved] = useState(false);
  const [formData, setFormData] = useState({
    whisper_model: 'small.en',
    whisper_device: 'cpu',
    ollama_host: 'http://localhost:11434',
    ollama_model: 'moondream',
    frame_sample_rate: 2.0,
    min_clip_duration: 30,
    max_clip_duration: 45,
    max_clips: 5,
    sfx_enabled: true,
    sfx_volume: 0.4,
  });

  useEffect(() => {
    if (isOpen) {
      loadSettings();
    }
  }, [isOpen]);

  const loadSettings = async () => {
    setLoading(true);
    try {
      const data = await fetchSettings();
      setFormData(data);
    } catch (err) {
      console.error('Error fetching settings', err);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const handleSave = async () => {
    try {
      await updateSettings(formData);
      setSaved(true);
      setTimeout(() => {
        setSaved(false);
        onClose();
      }, 1000);
    } catch (err) {
      alert(`Save error: ${err.message}`);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-studio-900 border border-studio-700 rounded-3xl w-full max-w-2xl max-h-[90vh] overflow-y-auto shadow-2xl">
        {/* Modal Header */}
        <div className="p-6 border-b border-studio-800 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <Sliders className="w-5 h-5 text-purple-400" />
            <h3 className="text-lg font-bold text-white">
              Studio & Hardware Diagnostics
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-gray-400 hover:text-white hover:bg-studio-800 transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 space-y-6 text-sm">
          {/* Hardware notice for RTX 3050 4GB */}
          <div className="p-4 rounded-xl bg-purple-950/40 border border-purple-800/60 text-xs text-purple-200 flex items-start gap-3">
            <Cpu className="w-5 h-5 text-purple-400 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold text-white">NVIDIA RTX 3050 (4 GB VRAM) Profile Active</p>
              <p className="mt-1 text-gray-300">
                Memory protection is enabled. If VRAM exceeds 3.5 GB, transcription automatically defaults to CPU int8 mode and vision prompts use Ollama CPU inference.
              </p>
            </div>
          </div>

          {/* Section: Whisper Settings */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2 mb-3">
              <Mic className="w-4 h-4 text-purple-400" />
              Speech Transcription (faster-whisper)
            </h4>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">Whisper Model</label>
                <select
                  value={formData.whisper_model}
                  onChange={(e) => handleChange('whisper_model', e.target.value)}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white"
                >
                  <option value="small.en">small.en (High Accuracy - Recommended)</option>
                  <option value="base.en">base.en (Ultra-fast fallback)</option>
                  <option value="tiny.en">tiny.en (Minimal RAM)</option>
                </select>
              </div>

              <div>
                <label className="block text-xs text-gray-400 mb-1">Inference Device</label>
                <select
                  value={formData.whisper_device}
                  onChange={(e) => handleChange('whisper_device', e.target.value)}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white"
                >
                  <option value="cpu">CPU (Safe for 4GB VRAM)</option>
                  <option value="cuda">CUDA GPU (Requires compatible cuDNN)</option>
                </select>
              </div>
            </div>
          </div>

          {/* Section: Ollama & Moondream Vision */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2 mb-3">
              <Eye className="w-4 h-4 text-cyan-400" />
              Vision AI Model (Ollama)
            </h4>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">Ollama Host URL</label>
                <input
                  type="text"
                  value={formData.ollama_host}
                  onChange={(e) => handleChange('ollama_host', e.target.value)}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white font-mono text-xs"
                />
              </div>

              <div>
                <label className="block text-xs text-gray-400 mb-1">Vision Model Name</label>
                <input
                  type="text"
                  value={formData.ollama_model}
                  onChange={(e) => handleChange('ollama_model', e.target.value)}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white font-mono text-xs"
                />
              </div>
            </div>
          </div>

          {/* Section: Analysis & Sampling */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2 mb-3">
              <Sliders className="w-4 h-4 text-amber-400" />
              Gameplay Sampling & Durations
            </h4>
            <div className="grid grid-cols-3 gap-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">Frame Interval (Sec)</label>
                <input
                  type="number"
                  step="0.5"
                  value={formData.frame_sample_rate}
                  onChange={(e) => handleChange('frame_sample_rate', Number(e.target.value))}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white font-mono"
                />
              </div>

              <div>
                <label className="block text-xs text-gray-400 mb-1">Min Duration (Sec)</label>
                <input
                  type="number"
                  value={formData.min_clip_duration}
                  onChange={(e) => handleChange('min_clip_duration', Number(e.target.value))}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white font-mono"
                />
              </div>

              <div>
                <label className="block text-xs text-gray-400 mb-1">Max Duration (Sec)</label>
                <input
                  type="number"
                  value={formData.max_clip_duration}
                  onChange={(e) => handleChange('max_clip_duration', Number(e.target.value))}
                  className="w-full bg-studio-850 border border-studio-700 rounded-lg px-3 py-2 text-white font-mono"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="p-6 border-t border-studio-800 flex justify-end gap-3">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl text-xs font-semibold text-gray-400 hover:text-white transition"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-bold text-xs transition shadow-lg shadow-purple-900/30"
          >
            {saved ? (
              <>
                <Check className="w-4 h-4 text-emerald-300" />
                <span>Saved!</span>
              </>
            ) : (
              <>
                <Save className="w-4 h-4" />
                <span>Save Settings</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
