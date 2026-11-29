"""Multi-format transcription exporters (SRT, VTT, TXT, MD, CSV, JSON)."""

import csv
import json
import os
import time

from whisper_app.core.media import (
    format_srt_time,
    format_time,
    format_vtt_time,
    split_subtitle_cues,
)


def export_transcription_outputs(
    file_path,
    raw_segments,
    speakers,
    total_duration,
    detected_lang,
    options,
):
    """Builds and writes all enabled export formats, returning a dict of {fmt: path}."""
    if options.get("use_custom_output", False) and options.get("custom_output_dir"):
        out_dir = options["custom_output_dir"]
        if options.get("subfolder_by_date", False):
            out_dir = os.path.join(out_dir, time.strftime("%Y-%m-%d"))
    else:
        out_dir = os.path.dirname(file_path)

    os.makedirs(out_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(file_path))[0]
    duration_str = format_time(total_duration)
    model_name = options.get("model", "large-v3-turbo")
    diarize = options.get("diarize", False)
    wrap_subtitles = options.get("wrap_subtitles", True)
    max_chars = options.get("max_chars_per_line", 42)

    srt_entries = []
    vtt_entries = ["WEBVTT\n\n"]
    txt_entries = []
    md_entries = [
        f"# Transcription: {base_name}\n\n",
        f"- **File:** `{os.path.basename(file_path)}`\n",
        f"- **Duration:** {duration_str}\n",
        f"- **Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n",
        f"- **Whisper Model:** `{model_name}` ({options.get('precision_mode', 'fast')})\n\n",
        "---\n\n",
    ]
    csv_rows = [["ID", "Speaker", "Start", "End", "Text"]] if diarize else [["ID", "Start", "End", "Text"]]
    json_segments = []

    cue_index = 1
    for seg_info, speaker in zip(raw_segments, speakers):
        i = seg_info["id"]
        s_start = seg_info["start"]
        s_end = seg_info["end"]
        text_clean = seg_info["text"]
        display_text = f"[{speaker}] {text_clean}" if speaker else text_clean

        if wrap_subtitles:
            cues = split_subtitle_cues(display_text, s_start, s_end, max_chars=max_chars, max_lines=2)
        else:
            cues = [(s_start, s_end, display_text)]

        for c_start, c_end, c_text in cues:
            srt_entries.append(f"{cue_index}\n{format_srt_time(c_start)} --> {format_srt_time(c_end)}\n{c_text}\n\n")
            vtt_entries.append(f"{cue_index}\n{format_vtt_time(c_start)} --> {format_vtt_time(c_end)}\n{c_text}\n\n")
            cue_index += 1

        txt_entries.append(display_text)
        if speaker:
            md_entries.append(f"**[{format_time(s_start)}] {speaker}:** {text_clean}\n\n")
            csv_rows.append([i, speaker, format_time(s_start), format_time(s_end), text_clean])
        else:
            md_entries.append(f"**[{format_time(s_start)}]** {text_clean}\n\n")
            csv_rows.append([i, format_time(s_start), format_time(s_end), text_clean])

        seg_dict = {"id": i, "start": s_start, "end": s_end, "text": text_clean}
        if speaker:
            seg_dict["speaker"] = speaker
        if seg_info.get("words") is not None:
            seg_dict["words"] = seg_info["words"]
        json_segments.append(seg_dict)

    saved_files = {}
    targets = [
        ("srt", options.get("export_srt", True), lambda f: f.writelines(srt_entries)),
        ("vtt", options.get("export_vtt", False), lambda f: f.writelines(vtt_entries)),
        ("txt", options.get("export_txt", True), lambda f: f.write("\n\n".join(txt_entries) + "\n")),
        ("md", options.get("export_md", True), lambda f: f.writelines(md_entries)),
    ]
    for ext, enabled, writer_fn in targets:
        if enabled:
            path = os.path.join(out_dir, f"{base_name}.{ext}")
            with open(path, "w", encoding="utf-8") as f:
                writer_fn(f)
            saved_files[ext] = path

    if options.get("export_csv", False):
        csv_path = os.path.join(out_dir, f"{base_name}.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(csv_rows)
        saved_files["csv"] = csv_path

    if options.get("export_json", False):
        json_path = os.path.join(out_dir, f"{base_name}.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "file": file_path,
                    "duration": total_duration,
                    "language": detected_lang,
                    "segments": json_segments,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )
        saved_files["json"] = json_path

    return saved_files
