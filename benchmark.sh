#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
uv venv --allow-existing --python 3.14 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
mkdir -p work
cd work
fetch() {
    if [[ ! -s "$2" ]]; then
        curl --fail --location --retry 3 --silent --show-error "$1" -o "$2.part"
        mv "$2.part" "$2"
    fi
}
fetch 'https://archive.org/download/SteveJobsStanfordCollegeSpeech/Steve%20Jobs%20Stanford%20college%20speech.mp4' Jobs.mp4
echo '09863d1e244613c8aac492f16cf82bdff40ce2543c0f857a9bc0ad3f618e621d  Jobs.mp4' | shasum -a 256 -c -
fetch https://book.stevejobsarchive.com/ book.html
python ../prepare.py
ffmpeg -v error -y -i Jobs.mp4 -ar 16000 -ac 1 jobs.wav
rev=c2e03f26442ab2e4b9e14c3919a85eede2f86d84
if [[ ! -d tinyasr/.git ]]; then
    git init -q tinyasr
    git -C tinyasr sparse-checkout set --no-cone "/src/" "/include/" "/Cargo.toml" "/models/en-ru-uk.tzf.gz" "/models/silero_vad.onnx.gz"
fi
if ! git -C tinyasr cat-file -e "$rev" 2>/dev/null; then
    git -C tinyasr remote get-url origin >/dev/null 2>&1 || git -C tinyasr remote add origin https://github.com/dkaraush/tinyasr.git
    git -C tinyasr fetch --filter=blob:none --depth=1 origin "$rev"
fi
git -C tinyasr checkout -q --detach "$rev"
(cd tinyasr && cargo build --release --features c-api)
clang -Itinyasr/include ../tiny.c tinyasr/target/release/libtinyasr.a -o run
gzip -dc tinyasr/models/en-ru-uk.tzf.gz > english.tzf
gzip -dc tinyasr/models/silero_vad.onnx.gz > vad.onnx
ffmpeg -v error -i jobs.wav -f f32le - | time ./run english.tzf vad.onnx > tiny.jsonl
python ../convert.py
python ../recognize.py turbo
python ../recognize.py large
python ../score.py
