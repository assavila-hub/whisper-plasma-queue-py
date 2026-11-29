"""Pure-Python thread-safe transcription queue engine for TUI and Web interfaces."""

import json
import os
import queue
import threading
import time
import urllib.error
import urllib.request
import uuid
import psutil
from faster_whisper import WhisperModel

from whisper_app.core.config import append_history, load_app_config, save_app_config
from whisper_app.core.diarization import diarize_segments
from whisper_app.core.exporters import export_transcription_outputs
from whisper_app.core.media import (
    detect_best_device,
    extract_audio_pcm_stream,
    format_size,
    format_time,
    get_media_info,
)


class QueueEngine:
    """Headless transcription queue manager backed by Python stdlib threads."""

    def __init__(self):
        self.config = load_app_config()
        self.tasks = []
        self.tasks_lock = threading.RLock()
        self.live_lines = []
        self.is_running = True
        self.is_paused = False
        self.cancel_current = False

        self._model = None
        self._model_key = None
        self._process = psutil.Process()
        self._probe_queue = queue.Queue()

        self._probe_thread = threading.Thread(target=self._probe_loop, daemon=True)
        self._worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self._probe_thread.start()
        self._worker_thread.start()

    def stop(self):
        self.is_running = False
        self.cancel_current = True
        self._probe_queue.put(None)
        self._probe_thread.join(timeout=2)
        self._worker_thread.join(timeout=5)

    def update_config(self, updates):
        with self.tasks_lock:
            self.config.update(updates)
            save_app_config(self.config)
            return self.config.copy()

    def add_files(self, paths):
        added = []
        with self.tasks_lock:
            opts = self.config.copy()
            for path in paths:
                if not path or not os.path.exists(path):
                    continue
                if any(t["path"] == path for t in self.tasks):
                    continue
                size_bytes = os.path.getsize(path)
                task = {
                    "id": str(uuid.uuid4()),
                    "path": path,
                    "filename": os.path.basename(path),
                    "size_bytes": size_bytes,
                    "size_str": format_size(size_bytes),
                    "duration_sec": 0.0,
                    "duration_str": "--:--",
                    "pct": 0,
                    "elapsed": "--:--",
                    "eta": "--:--",
                    "speed": "--",
                    "cpu": "--",
                    "ram": "--",
                    "status": "Pending",
                    "options": opts.copy(),
                    "output_files": {},
                    "live_lines": [],
                }
                self.tasks.append(task)
                added.append(task["id"])
                self._probe_queue.put((task["id"], path))
        return added

    def get_snapshot(self):
        with self.tasks_lock:
            return {
                "is_paused": self.is_paused,
                "config": self.config.copy(),
                "tasks": [
                    {k: v for k, v in t.items() if k != "options"}
                    for t in self.tasks
                ],
                "live_lines": list(self.live_lines[-40:]),
            }

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        return self.is_paused

    def clear_completed(self):
        with self.tasks_lock:
            self.tasks = [
                t for t in self.tasks
                if t["status"] not in ("Completed", "Canceled") and not t["status"].startswith("Error")
            ]

    def cancel_task(self, task_id):
        with self.tasks_lock:
            task = next((t for t in self.tasks if t["id"] == task_id), None)
            if not task:
                return False
            if task["status"] == "Processing":
                self.cancel_current = True
                return True
            if task["status"] == "Pending":
                task["status"] = "Canceled"
                return True
        return False

    def retry_task(self, task_id):
        with self.tasks_lock:
            task = next((t for t in self.tasks if t["id"] == task_id), None)
            if not task or (task["status"] != "Canceled" and not task["status"].startswith("Error")):
                return False
            task.update({
                "status": "Pending", "pct": 0, "elapsed": "--:--", "eta": "--:--",
                "speed": "--", "cpu": "--", "ram": "--", "live_lines": [],
            })
            return True

    def move_task(self, task_id, direction):
        with self.tasks_lock:
            idx = next((i for i, t in enumerate(self.tasks) if t["id"] == task_id), None)
            if idx is None:
                return False
            target = idx - 1 if direction < 0 else idx + 1
            if 0 <= target < len(self.tasks):
                self.tasks[idx], self.tasks[target] = self.tasks[target], self.tasks[idx]
                return True
        return False

    def delete_task(self, task_id):
        return self.delete_tasks([task_id])

    def delete_tasks(self, task_ids):
        ids = set(task_ids or [])
        with self.tasks_lock:
            for t in self.tasks:
                if t["id"] in ids and t["status"] == "Processing":
                    self.cancel_current = True
            before = len(self.tasks)
            self.tasks = [t for t in self.tasks if t["id"] not in ids]
            return len(self.tasks) != before

    def _probe_loop(self):
        while self.is_running:
            try:
                item = self._probe_queue.get(timeout=0.5)
            except queue.Empty:
                continue
            if item is None or not self.is_running:
                break
            task_id, path = item
            size_bytes, duration_sec = get_media_info(path)
            with self.tasks_lock:
                task = next((t for t in self.tasks if t["id"] == task_id), None)
                if task:
                    task["size_bytes"] = size_bytes
                    task["size_str"] = format_size(size_bytes)
                    task["duration_sec"] = duration_sec
                    task["duration_str"] = format_time(duration_sec)

    def _get_or_load_model(self, model_name, device_mode):
        device, compute_type = detect_best_device(device_mode)
        key = (model_name, device, compute_type)
        if self._model is None or self._model_key != key:
            total_cores = os.cpu_count() or 8
            threads = max(2, total_cores - 2) if device == "cpu" else 4
            self._model = WhisperModel(
                model_name, device=device, compute_type=compute_type,
                cpu_threads=threads, num_workers=1,
            )
            self._model_key = key
        return self._model

    def _next_pending(self):
        with self.tasks_lock:
            for task in self.tasks:
                if task["status"] == "Pending":
                    task["status"] = "Processing"
                    opts = self.config.copy()
                    task["options"] = opts
                    return task["id"], task["path"], task["duration_sec"], opts.copy()
        return None

    def _worker_loop(self):
        while self.is_running:
            if self.is_paused:
                time.sleep(0.4)
                continue
            item = self._next_pending()
            if not item:
                time.sleep(0.4)
                continue

            task_id, file_path, pre_duration, options = item
            self.cancel_current = False

            try:
                model_name = options.get("model", "large-v3-turbo")
                model = self._get_or_load_model(model_name, options.get("device_mode", "auto"))
                lang = options.get("language", "auto")
                lang = None if lang == "auto" else lang
                beam_size = 5 if options.get("precision_mode", "fast") == "accurate" else 1
                word_ts = options.get("word_timestamps", False)
                initial_prompt = options.get("initial_prompt", "").strip() or None

                audio_input = extract_audio_pcm_stream(file_path)
                segments, info = model.transcribe(
                    audio_input,
                    language=lang,
                    task=options.get("task", "transcribe"),
                    beam_size=beam_size,
                    best_of=beam_size,
                    vad_filter=True,
                    vad_parameters=dict(min_silence_duration_ms=500),
                    condition_on_previous_text=False,
                    compression_ratio_threshold=2.4,
                    no_speech_threshold=0.6,
                    repetition_penalty=1.1,
                    word_timestamps=word_ts,
                    initial_prompt=initial_prompt,
                )

                total_duration = info.duration if (info and info.duration > 0) else max(1.0, pre_duration)
                duration_str = format_time(total_duration)
                start_wall = time.time()
                self._process.cpu_percent(interval=None)
                raw_segments = []

                for i, seg in enumerate(segments, start=1):
                    if self.cancel_current or not self.is_running:
                        break
                    text_clean = seg.text.strip()
                    line = f"[{format_time(seg.start)} -> {format_time(seg.end)}] {text_clean}"
                    words_list = None
                    if word_ts and seg.words:
                        words_list = [
                            {"word": w.word, "start": w.start, "end": w.end, "probability": getattr(w, "probability", 1.0)}
                            for w in seg.words
                        ]
                    raw_segments.append({
                        "id": i, "start": seg.start, "end": seg.end,
                        "text": text_clean, "words": words_list,
                    })

                    elapsed = time.time() - start_wall
                    pct = min(99, int((seg.end / total_duration) * 100))
                    speed_f = (seg.end / elapsed) if (seg.end > 0 and elapsed > 0) else 0.0
                    eta_str = format_time(max(0.0, total_duration - seg.end) / speed_f) if speed_f > 0 else "--:--"
                    speed_str = f"{speed_f:.1f}x" if speed_f > 0 else "--"
                    cpu_pct = self._process.cpu_percent(interval=None)
                    ram_mb = self._process.memory_info().rss / (1024 * 1024)
                    ram_str = f"{ram_mb:.0f} MB" if ram_mb < 1024 else f"{ram_mb / 1024:.2f} GB"

                    with self.tasks_lock:
                        self.live_lines.append(line)
                        self.live_lines = self.live_lines[-200:]
                        task = next((t for t in self.tasks if t["id"] == task_id), None)
                        if task:
                            task["live_lines"].append(line)
                            task.update({
                                "pct": pct, "duration_sec": total_duration, "duration_str": duration_str,
                                "elapsed": format_time(elapsed), "eta": eta_str, "speed": speed_str,
                                "cpu": f"{cpu_pct:.0f}%", "ram": ram_str,
                            })

                total_elapsed = format_time(time.time() - start_wall)
                if self.cancel_current:
                    with self.tasks_lock:
                        task = next((t for t in self.tasks if t["id"] == task_id), None)
                        if task:
                            task.update({"pct": 0, "status": "Canceled", "elapsed": total_elapsed, "eta": "--:--", "speed": "--"})
                else:
                    speakers = diarize_segments(audio_input, raw_segments) if options.get("diarize", False) else [None] * len(raw_segments)
                    detected_lang = info.language if info else lang
                    saved_files = export_transcription_outputs(
                        file_path, raw_segments, speakers, total_duration, detected_lang, options
                    )
                    with self.tasks_lock:
                        task = next((t for t in self.tasks if t["id"] == task_id), None)
                        if task:
                            task.update({
                                "pct": 100, "status": "Completed", "elapsed": total_elapsed,
                                "eta": "00:00", "speed": "--", "output_files": saved_files,
                            })
                    append_history({
                        "id": task_id,
                        "filename": os.path.basename(file_path),
                        "path": file_path,
                        "duration_sec": total_duration,
                        "duration_str": duration_str,
                        "elapsed": total_elapsed,
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "output_files": saved_files,
                        "model": model_name,
                    })
            except Exception as e:
                with self.tasks_lock:
                    task = next((t for t in self.tasks if t["id"] == task_id), None)
                    if task:
                        task["status"] = f"Error: {str(e)[:45]}"


def fetch_ollama_models(ollama_url):
    """Fetches locally installed Ollama models synchronously."""
    url = ollama_url.rstrip("/")
    try:
        req = urllib.request.Request(f"{url}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return [m.get("name", "") for m in data.get("models", []) if m.get("name")]
    except Exception:
        return []
