"""Lightweight offline acoustic speaker diarization using pure NumPy."""

import numpy as np


def _extract_segment_embedding(audio_slice, sample_rate=16000, n_bands=16):
    """Extracts a normalized spectral + pitch-proxy embedding for a speech segment."""
    if len(audio_slice) < 400:
        return None

    frame_len = int(0.025 * sample_rate)  # 400 samples (25 ms)
    hop_len = int(0.010 * sample_rate)    # 160 samples (10 ms)
    if len(audio_slice) < frame_len:
        return None

    n_frames = 1 + (len(audio_slice) - frame_len) // hop_len
    if n_frames <= 0:
        return None

    # Cap frames per segment for speed on very long segments
    step = max(1, n_frames // 150)
    window = np.hamming(frame_len).astype(np.float32)

    band_edges = np.geomspace(80, sample_rate / 2, n_bands + 1)
    freqs = np.fft.rfftfreq(frame_len, d=1.0 / sample_rate)
    band_masks = [
        (freqs >= band_edges[i]) & (freqs < band_edges[i + 1])
        for i in range(n_bands)
    ]

    frame_feats = []
    for idx in range(0, n_frames, step):
        start_i = idx * hop_len
        frame = audio_slice[start_i:start_i + frame_len] * window
        energy = float(np.mean(frame * frame))
        if energy < 1e-7:
            continue
        spec = np.abs(np.fft.rfft(frame)) + 1e-8
        band_energies = [
            float(np.log(np.mean(spec[mask] ** 2) + 1e-8)) if np.any(mask) else 0.0
            for mask in band_masks
        ]
        # Zero-crossing rate + spectral centroid proxy
        zcr = float(np.mean(np.abs(np.diff(np.signbit(frame)))))
        centroid = float(np.sum(freqs * spec) / np.sum(spec)) / (sample_rate / 2.0)
        frame_feats.append(band_energies + [zcr, centroid])

    if not frame_feats:
        return None

    mat = np.array(frame_feats, dtype=np.float32)
    vec = np.concatenate([np.mean(mat, axis=0), np.std(mat, axis=0)])
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec = vec / norm
    return vec


def _kmeans_cosine(vectors, k, max_iter=25):
    """Deterministic cosine-similarity k-means clustering."""
    n = len(vectors)
    if k <= 1 or n <= 1:
        return [0] * n

    # Farthest-first initialization for deterministic separation
    centroids = [vectors[0]]
    for _ in range(1, min(k, n)):
        sims = np.array([max(float(np.dot(v, c)) for c in centroids) for v in vectors])
        next_idx = int(np.argmin(sims))
        centroids.append(vectors[next_idx])

    centroids = np.array(centroids, dtype=np.float32)
    labels = np.zeros(n, dtype=int)

    for _ in range(max_iter):
        sim_matrix = vectors @ centroids.T
        new_labels = np.argmax(sim_matrix, axis=1)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for c_idx in range(len(centroids)):
            members = vectors[labels == c_idx]
            if len(members) > 0:
                mean_vec = np.mean(members, axis=0)
                norm = np.linalg.norm(mean_vec)
                if norm > 0:
                    centroids[c_idx] = mean_vec / norm

    return labels.tolist()


def diarize_segments(audio_np, segments, sample_rate=16000, max_speakers=4):
    """
    Assigns speaker labels ('Speaker 1', 'Speaker 2', ...) to segments.
    Returns a list of speaker labels aligned with `segments`.
    """
    if not segments or not isinstance(audio_np, np.ndarray) or audio_np.ndim != 1 or len(audio_np) == 0:
        return ["Speaker 1"] * len(segments)

    embeddings = []
    valid_indices = []
    total_samples = len(audio_np)

    for idx, seg in enumerate(segments):
        s_idx = max(0, int(seg["start"] * sample_rate))
        e_idx = min(total_samples, int(seg["end"] * sample_rate))
        emb = _extract_segment_embedding(audio_np[s_idx:e_idx], sample_rate=sample_rate)
        if emb is not None:
            embeddings.append(emb)
            valid_indices.append(idx)

    if len(embeddings) < 2:
        return ["Speaker 1"] * len(segments)

    mat = np.array(embeddings, dtype=np.float32)

    # Estimate speaker count via silhouette-like cosine separation (1..max_speakers)
    pairwise_sims = mat @ mat.T
    min_sim = float(np.min(pairwise_sims))
    if min_sim > 0.96:
        # Very homogeneous voice -> likely single speaker
        return ["Speaker 1"] * len(segments)

    best_k = 2
    best_score = -1.0
    upper_k = min(max_speakers, len(embeddings))
    for k in range(2, upper_k + 1):
        labels = _kmeans_cosine(mat, k)
        if len(set(labels)) < 2:
            continue
        intra = []
        inter = []
        for i in range(len(mat)):
            for j in range(i + 1, len(mat)):
                if labels[i] == labels[j]:
                    intra.append(pairwise_sims[i, j])
                else:
                    inter.append(pairwise_sims[i, j])
        if intra and inter:
            score = float(np.mean(intra) - np.mean(inter))
            if score > best_score:
                best_score = score
                best_k = k

    raw_labels = _kmeans_cosine(mat, best_k)

    # Remap labels in order of first appearance -> Speaker 1, Speaker 2, ...
    remap = {}
    assigned = ["Speaker 1"] * len(segments)
    for seg_idx, raw_lbl in zip(valid_indices, raw_labels):
        if raw_lbl not in remap:
            remap[raw_lbl] = f"Speaker {len(remap) + 1}"
        assigned[seg_idx] = remap[raw_lbl]

    # Propagate nearest valid speaker to any short unvoiced/skipped segments
    last_speaker = assigned[valid_indices[0]]
    for i in range(len(segments)):
        if i in valid_indices:
            last_speaker = assigned[i]
        else:
            assigned[i] = last_speaker

    return assigned
