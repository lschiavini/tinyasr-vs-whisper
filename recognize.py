"""English only. Use the same pause boundaries and rejection thresholds as the original run."""

import sys
import numpy as np
import mlx_whisper
from huggingface_hub import snapshot_download
from mlx_whisper.audio import load_audio


def chunks(samples):
    # 20 ms frames, 300 ms smoothing, 400 ms pause, 5–30 s chunks.
    n = len(samples) // 320
    rms = np.sqrt(np.mean(samples[: n * 320].reshape(n, 320) ** 2, axis=1))
    level = np.convolve(rms, np.ones(15) / 15, mode="same")
    threshold = np.percentile(level, 15) * 1.5
    start = 0
    while n - start > 1500:
        window = level[start + 250 : start + 1500]
        run = 0
        for i, value in enumerate(window):
            run = run + 1 if value < threshold else 0
            if run == 20:
                pivot = i - 10
                break
        else:
            pivot = int(np.argmin(window))
        end = start + 250 + pivot
        yield start * 320, samples[start * 320 : end * 320]
        start = end
    yield start * 320, samples[start * 320 :]


models = {
    "large": ("whisper-large-v3-mlx", "49e6aa286ad60c14352c404340ded53710378a11"),
    "turbo": ("whisper-large-v3-turbo", "a4aaeec0636e6fef84abdcbe3544cb2bf7e9f6fb"),
}
name = sys.argv[1]
repo, revision = models[name]
path = snapshot_download("mlx-community/" + repo, revision=revision)
audio = np.array(load_audio("jobs.wav"), dtype=np.float32)
with open(name + ".txt", "w") as output:
    for offset, chunk in chunks(audio):
        result = mlx_whisper.transcribe(
            chunk,
            path_or_hf_repo=path,
            language="en",
            verbose=None,
            condition_on_previous_text=False,
        )
        for segment in result["segments"]:
            text = segment["text"].strip()
            if (
                not text
                or segment["no_speech_prob"] > 0.6
                or segment["avg_logprob"] < -1
            ):
                continue
            t = int(offset / 16000 + segment["start"])
            print(f"[{t // 60:02}:{t % 60:02}] {text}", file=output)
