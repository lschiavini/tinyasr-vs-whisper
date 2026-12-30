# TinyASR vs Whisper on Steve Jobs’ Stanford speech

I ran the same speech twice. Whisper Turbo scored 8.81% word error on the first run and 1.04% on the second. The entire difference came from one pause.

At 5:32, Steve Jobs pauses for about five seconds. I listened to that part again. There’s some background noise, but he doesn’t say anything.

[**TinyASR**](https://github.com/dkaraush/tinyasr) skipped the pause on both runs. On the first run, **Whisper Large v3** added “Thank you.” **Whisper Large v3 Turbo** generated 179 words, including “I was so good” 43 times.

That one pause accounts for 179 of Turbo’s 203 errors in the first run. On the second run Turbo skipped the pause. Every other line of its timestamped transcript was identical.

## First run

I ran all three locally on an M3 Max using the same [15-minute video](https://archive.org/details/SteveJobsStanfordCollegeSpeech). I compared each transcript with the [Steve Jobs Archive edition of the speech](https://book.stevejobsarchive.com/#sid-1136).

| Model | Substitutions | Deletions | Insertions | Total edits | Word error rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Whisper Large v3 | 17 | 4 | 7 | 28 | **1.21%** |
| TinyASR | 27 | 7 | 6 | 40 | **1.74%** |
| Whisper Large v3 Turbo | 12 | 5 | 186 | 203 | **8.81%** |

Removing only Turbo’s 5:32 segment after the fact gives 24 edits (1.04%). That’s a way to measure the effect of the pause. The table keeps every model’s original output.

TinyASR processed 904 seconds of audio in 9.13 seconds with four threads. That’s one timed run of the native recognizer, including model loading and streamed audio input. The second run took 7.45 seconds. I didn’t collect comparable Whisper timings.

### Where the models differed on the first run

| Time | Reference | TinyASR | Whisper Large v3 | Turbo |
| --- | --- | --- | --- | --- |
| 3:10 | Coke bottles | coat bottles | coke bottles | Coke bottles |
| 5:32 | Pause | No words | Thank you | 179 extra words |
| 6:47 | Bob Noyce | Bob Noise | Bob Noyce | Bob Noyce |

The published speech differs from the recording. Around 2:10 Jobs says “the start in my life” where the archive has “my start in life.” All three got the audio right and still lost points. The scores measure agreement with that edition. One prepared English speech tells us little about meetings, other languages or noisy rooms.

## Second run

[Second run (CSV)](rerun.csv) · Whisper Large v3 scored 1.21%, TinyASR 1.74% and Turbo 1.04%. Large v3 and TinyASR produced identical transcripts across runs.

The rerun used a fresh checkout and cached Whisper weights. The standalone runner keeps the original English chunking and filters, and skips the original wrapper’s unused language detection pass. MLX Whisper can retry uncertain segments with sampling. I didn’t fix a random seed or log the decoder retries, so I can’t identify exactly why the outputs changed. Treat these as two observations. A stable ranking would need more runs and recordings.

## Run it on an Apple Silicon Mac

You need Git, the Xcode command line tools, Homebrew, FFmpeg, Rust with Cargo, and uv. Allow several GB for model weights and Python packages. The first run downloads the sources and models. Transcription runs locally.

If you need the command line tools, run `xcode-select --install` and finish the installer. With [Homebrew](https://brew.sh/) installed, run the following commands. Skip packages you already manage elsewhere.

```sh
brew install ffmpeg rust uv
git clone https://github.com/lschiavini/tinyasr-vs-whisper.git
cd tinyasr-vs-whisper
./benchmark.sh
```

The script creates a local Python environment and checks the video and reference against the original SHA-256 hashes. It builds TinyASR from a pinned commit and downloads the English/Russian/Ukrainian pack plus Silero VAD. Both MLX Whisper models use pinned Hugging Face revisions. An existing model cache can save a few GB.

Open `work/comparison.tsv` in a spreadsheet to inspect each disagreement with nearby words. An em dash means no words at that position. The individual transcripts are in `work/tiny.txt`, `work/large.txt` and `work/turbo.txt`. All downloads and transcripts stay out of Git.

```sh
# Recompute scores without running the models again
source .venv/bin/activate
(cd work && python ../score.py)
diff -u results.csv work/results.csv  # Differences are possible
python -m unittest
```

To listen to the pause with FFplay, run `ffplay -nodisp -autoexit -ss 329 -t 11 work/jobs.wav`.

## How scoring works

1. FFmpeg decodes the full video to mono 16 kHz PCM. TinyASR uses file mode, English, beam 4 and four threads. [MLX Whisper](https://github.com/ml-explore/mlx-examples/tree/main/whisper) uses English and independent chunks of up to 30 seconds split at quiet points. The runner drops segments with no-speech probability above 0.6 or mean log probability below −1. The pipelines handle silence differently.
2. The scorer keeps segments starting from 00:23 up to but excluding 14:45. That leaves out Stanford’s announcements and the opening thanks before the published text. These boundaries are specific to this video.
3. The same English normalizer handles case, punctuation, contractions and numbers for all texts. [JiWER](https://github.com/jitsi/jiwer) computes the minimum word edits divided by 2,305 normalized reference words. Formatting and contraction choices can still affect alignment.

[Original scores (CSV)](results.csv) · [Scoring code](score.py) · [TinyASR runner](tiny.c) · [Whisper runner](recognize.py)
