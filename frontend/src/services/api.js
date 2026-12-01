/**
 * AI Gaming Clips Studio - Frontend API Client
 */

const API_BASE = window.location.origin;

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/api/health`);
  if (!res.ok) throw new Error(`Health check failed: ${res.statusText}`);
  return res.json();
}

export async function fetchGpuStatus() {
  const res = await fetch(`${API_BASE}/api/gpu-status`);
  if (!res.ok) throw new Error('Failed to fetch GPU status');
  return res.json();
}

export async function fetchOllamaStatus() {
  const res = await fetch(`${API_BASE}/api/ollama-status`);
  if (!res.ok) throw new Error('Failed to fetch Ollama status');
  return res.json();
}

export async function fetchSettings() {
  const res = await fetch(`${API_BASE}/api/settings`);
  if (!res.ok) throw new Error('Failed to fetch settings');
  return res.json();
}

export async function updateSettings(settings) {
  const res = await fetch(`${API_BASE}/api/settings`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(settings),
  });
  if (!res.ok) throw new Error('Failed to update settings');
  return res.json();
}

export async function uploadVideo(file, onProgress) {
  const formData = new FormData();
  formData.append('file', file);

  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open('POST', `${API_BASE}/api/upload`);

    if (xhr.upload && onProgress) {
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) {
          const percent = Math.round((e.loaded / e.total) * 100);
          onProgress(percent);
        }
      };
    }

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          resolve(JSON.parse(xhr.responseText));
        } catch (err) {
          reject(new Error('Invalid response from server'));
        }
      } else {
        try {
          const err = JSON.parse(xhr.responseText);
          reject(new Error(err.detail || 'Upload failed'));
        } catch {
          reject(new Error(`Upload failed with status ${xhr.status}`));
        }
      }
    };

    xhr.onerror = () => reject(new Error('Network error during upload'));
    xhr.send(formData);
  });
}

export async function startAnalysis(jobId) {
  const res = await fetch(`${API_BASE}/api/analysis/start/${jobId}`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to start analysis');
  return res.json();
}

export async function getAnalysisStatus(jobId) {
  const res = await fetch(`${API_BASE}/api/analysis/status/${jobId}`);
  if (!res.ok) throw new Error('Failed to get status');
  return res.json();
}

export async function listJobs() {
  const res = await fetch(`${API_BASE}/api/analysis/jobs`);
  if (!res.ok) throw new Error('Failed to list jobs');
  return res.json();
}

export async function getClips(jobId) {
  const res = await fetch(`${API_BASE}/api/clips/${jobId}`);
  if (!res.ok) throw new Error('Failed to fetch clips');
  return res.json();
}

export async function getRenderedClips(jobId) {
  const res = await fetch(`${API_BASE}/api/clips/${jobId}/rendered`);
  if (!res.ok) throw new Error('Failed to fetch rendered clips');
  return res.json();
}

export async function getClipForEditor(jobId, clipIndex) {
  const res = await fetch(`${API_BASE}/api/editor/${jobId}/${clipIndex}`);
  if (!res.ok) throw new Error('Failed to fetch clip for editor');
  return res.json();
}

export async function updateClipEdit(jobId, clipIndex, editData) {
  const res = await fetch(`${API_BASE}/api/clips/${jobId}/edit/${clipIndex}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(editData),
  });
  if (!res.ok) throw new Error('Failed to update clip edit');
  return res.json();
}

export async function reRenderClip(jobId, clipIndex) {
  const res = await fetch(`${API_BASE}/api/editor/${jobId}/${clipIndex}/re-render`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to re-render clip');
  return res.json();
}

export async function openFolder(jobId) {
  const res = await fetch(`${API_BASE}/api/export/${jobId}/open-folder`);
  if (!res.ok) throw new Error('Failed to open output folder');
  return res.json();
}

export function getThumbnailUrl(jobId, clipIndex) {
  return `${API_BASE}/api/clips/${jobId}/thumbnail/${clipIndex}`;
}

export function getVideoUrl(jobId, clipIndex) {
  return `${API_BASE}/api/clips/${jobId}/video/${clipIndex}`;
}

export function getDownloadUrl(jobId, clipIndex) {
  return `${API_BASE}/api/export/${jobId}/download/${clipIndex}`;
}

export function createProgressWebSocket(jobId, onMessage, onError, onClose) {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${protocol}//${window.location.host}/ws/progress/${jobId}`;
  const ws = new WebSocket(wsUrl);

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onMessage(data);
    } catch (e) {
      console.error('Error parsing WebSocket message', e);
    }
  };

  if (onError) ws.onerror = onError;
  if (onClose) ws.onclose = onClose;

  return ws;
}
