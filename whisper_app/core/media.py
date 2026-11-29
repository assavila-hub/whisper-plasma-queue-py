"""Media utilities, native KDE dialogs, device detection, and subtitle formatting."""

import os
import shutil
import subprocess
import textwrap
import numpy as np
import ctranslate2


def choose_files_native(title="Select Audio / Video Files", start_dir=""):
    """Opens the native KDE Plasma file picker with full Dolphin capabilities."""
    start_dir = start_dir or os.path.expanduser("~")
    if shutil.which("kdialog"):
        filter_str = (
            "*.mp4 *.mkv *.avi *.mov *.webm *.flv *.wmv *.ts *.m4v *.3gp *.ogv "
            "*.mp3 *.wav *.m4a *.aac *.flac *.ogg *.opus *.wma *.aiff *.alac *.m4b|Media Files\n*|All Files"
        )
        cmd = [
            "kdialog", "--title", title, "--multiple", "--separate-output",
            "--getopenfilename", start_dir, filter_str
        ]
        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            if res.returncode == 0:
                return [line.strip() for line in res.stdout.strip().split("\n") if line.strip()]
        except Exception:
            pass

    if shutil.which("zenity"):
        try:
            res = subprocess.run(
                ["zenity", "--file-selection", "--multiple", "--separator=\n", f"--title={title}", f"--filename={start_dir}/"],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
            )
            if res.returncode == 0:
                return [line.strip() for line in res.stdout.strip().split("\n") if line.strip()]
        except Exception:
            pass
    return []


def choose_folder_native(title="Select Media Folder", start_dir=""):
    """Opens the native KDE Plasma directory selector."""
    start_dir = start_dir or os.path.expanduser("~")
    if shutil.which("kdialog"):
        cmd = ["kdialog", "--title", title, "--getexistingdirectory", start_dir]
        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip()
        except Exception:
            pass

    if shutil.which("zenity"):
        try:
            res = subprocess.run(
                ["zenity", "--file-selection", "--directory", f"--title={title}", f"--filename={start_dir}/"],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
            )
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip()
        except Exception:
            pass
    return ""


def detect_best_device(preferred_mode="auto"):
    """Detects CUDA GPU or CPU compute types with optimal quantization."""
    if preferred_mode == "cpu":
        return "cpu", "int8"
    try:
        if preferred_mode in ["auto", "cuda"] and ctranslate2.get_cuda_device_count() > 0:
            return "cuda", "float16"
    except Exception:
        pass
    return "cpu", "int8"


def get_media_info(path):
    """Extracts media file size in bytes and duration in seconds via ffprobe."""
    size_bytes = os.path.getsize(path) if os.path.exists(path) else 0
    duration_sec = 0.0
    try:
        res = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=5
        )
        duration_sec = float(res.stdout.strip())
    except Exception:
        duration_sec = 0.0
    return size_bytes, duration_sec


def format_size(bytes_val):
    if bytes_val < 1024 * 1024:
        return f"{bytes_val / 1024:.1f} KB"
    elif bytes_val < 1024 * 1024 * 1024:
        return f"{bytes_val / (1024 * 1024):.1f} MB"
    return f"{bytes_val / (1024 ** 3):.2f} GB"


def format_time(seconds):
    if seconds <= 0:
        return "--:--"
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def _format_subtitle_time(seconds, sep=","):
    """Formats seconds into HH:MM:SS{sep}mmm without rounding overflow (e.g., 1000 ms)."""
    total_ms = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(total_ms, 3600 * 1000)
    mins, rem = divmod(rem, 60 * 1000)
    secs, msecs = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d}{sep}{msecs:03d}"


def format_srt_time(seconds):
    return _format_subtitle_time(seconds, ",")


def format_vtt_time(seconds):
    return _format_subtitle_time(seconds, ".")


def wrap_subtitle_text(text, max_chars=42, max_lines=2):
    """Wraps subtitle lines cleanly following broadcast standards (max characters and lines)."""
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        return text

    wrapped_lines = textwrap.wrap(cleaned, width=max_chars, break_long_words=False, break_on_hyphens=False)
    if max_lines and max_lines > 0 and len(wrapped_lines) > max_lines:
        wrapped_lines = wrapped_lines[:max_lines]
    return "\n".join(wrapped_lines)


def split_subtitle_cues(text, start, end, max_chars=42, max_lines=2):
    """Splits a segment into multiple subtitle cues respecting max_chars per line and max_lines per cue."""
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        return [(start, end, text)]

    wrapped_lines = textwrap.wrap(cleaned, width=max_chars, break_long_words=False, break_on_hyphens=False)
    if not wrapped_lines:
        return [(start, end, cleaned)]

    if not max_lines or max_lines <= 0 or len(wrapped_lines) <= max_lines:
        return [(start, end, "\n".join(wrapped_lines))]

    chunks = [wrapped_lines[i:i + max_lines] for i in range(0, len(wrapped_lines), max_lines)]
    chunk_texts = ["\n".join(chunk) for chunk in chunks]
    total_chars = sum(len(t) for t in chunk_texts) or 1
    duration = max(0.0, end - start)

    cues = []
    cur_start = start
    for idx, chunk_text in enumerate(chunk_texts):
        if idx == len(chunk_texts) - 1:
            cur_end = end
        else:
            cur_end = cur_start + duration * (len(chunk_text) / total_chars)
        cues.append((cur_start, cur_end, chunk_text))
        cur_start = cur_end
    return cues


def extract_audio_pcm_stream(file_path):
    """Extracts mono 16kHz PCM audio stream via FFmpeg into memory RAM."""
    cmd = [
        "ffmpeg", "-nostdin", "-threads", "0", "-i", file_path,
        "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"
    ]
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        raw_audio, _ = proc.communicate(timeout=600)
        if proc.returncode == 0 and len(raw_audio) > 0:
            return np.frombuffer(raw_audio, dtype=np.int16).astype(np.float32) / 32768.0
    except Exception:
        pass
    return file_path


def get_cpu_temperature():
    """Returns CPU package/core temperature in Celsius if available, else None."""
    try:
        import psutil
        temps = psutil.sensors_temperatures()
        for key in ("coretemp", "k10temp", "zenpower", "cpu_thermal", "acpitz"):
            if key in temps and temps[key]:
                return float(temps[key][0].current)
        for entries in temps.values():
            if entries:
                return float(entries[0].current)
    except Exception:
        pass
    try:
        for zone in sorted(os.listdir("/sys/class/thermal")):
            if zone.startswith("thermal_zone"):
                tfile = os.path.join("/sys/class/thermal", zone, "temp")
                if os.path.exists(tfile):
                    val = float(open(tfile).read().strip())
                    return val / 1000.0 if val > 200 else val
    except Exception:
        pass
    return None


def get_gpu_telemetry():
    """Returns NVIDIA GPU utilization and VRAM summary via nvidia-smi if available."""
    if not shutil.which("nvidia-smi"):
        return "GPU N/A"
    try:
        res = subprocess.run(
            ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=2
        )
        line = res.stdout.strip().splitlines()[0]
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 3:
            util = float(parts[0])
            used_gb = float(parts[1]) / 1024.0
            tot_gb = float(parts[2]) / 1024.0
            return f"GPU {util:.0f}% ({used_gb:.1f}/{tot_gb:.1f} GB)"
    except Exception:
        pass
    return "GPU N/A"


def get_system_telemetry():
    """Returns unified CPU, Temp, GPU, RAM, and Disk telemetry string."""
    import psutil
    cpu_pct = psutil.cpu_percent()
    temp = get_cpu_temperature()
    cpu_str = f"CPU {cpu_pct:.1f}% ({temp:.0f}°C)" if temp is not None else f"CPU {cpu_pct:.1f}%"

    gpu_str = get_gpu_telemetry()

    ram = psutil.virtual_memory()
    ram_used = ram.used / (1024 ** 3)
    ram_tot = ram.total / (1024 ** 3)
    ram_str = f"RAM {ram_used:.1f}/{ram_tot:.1f} GB ({ram.percent:.0f}%)"

    disk = psutil.disk_usage("/")
    disk_used = disk.used / (1024 ** 3)
    disk_tot = disk.total / (1024 ** 3)
    disk_str = f"Disk {disk_used:.0f}/{disk_tot:.0f} GB ({disk.percent:.0f}%)"

    return f"{cpu_str} | {gpu_str} | {ram_str} | {disk_str}"
