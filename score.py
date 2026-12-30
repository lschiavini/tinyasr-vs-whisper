"""Score the Stanford speech only. Run inside work/."""

import csv
from pathlib import Path
import jiwer
from whisper_normalizer.english import EnglishTextNormalizer

normalize = EnglishTextNormalizer()


def words(text):
    return normalize(text.replace("’", "'").replace("—", " ").replace("–", " ")).split()


def speech(name, skip_pause=False):
    lines = Path(name + ".txt").read_text().splitlines()
    return words(
        " ".join(
            line[8:]
            for line in lines
            if "[00:23]" <= line < "[14:45]"
            and not (skip_pause and line.startswith("[05:32]"))
        )
    )


def compare(ref, hyp):
    if not hyp:
        raise ValueError("Empty transcription")
    result = jiwer.process_words(" ".join(ref), " ".join(hyp))
    edits = [
        (x.ref_start_idx, x.ref_end_idx, hyp[x.hyp_start_idx : x.hyp_end_idx])
        for x in result.alignments[0]
        if x.type != "equal"
    ]
    counts = [result.substitutions, result.deletions, result.insertions]
    return edits, counts + [sum(counts), f"{100 * result.wer:.2f}%"]


def differences(ref, models):
    # Merge touching edits, including zero-width insertions at a word boundary.
    groups = []
    for i, j in sorted((i, j) for edits in models.values() for i, j, _ in edits):
        if groups and i <= groups[-1][1]:
            groups[-1][1] = max(groups[-1][1], j)
        else:
            groups.append([i, j])
    for i, j in groups:
        values = []
        for edits in models.values():
            local = ref[i:j]
            for start, end, replacement in reversed(edits):
                if i <= start <= j:
                    local[start - i : end - i] = replacement
            values.append(" ".join(local) or "—")
        yield [
            i + 1,
            " ".join(ref[max(0, i - 4) : i]),
            " ".join(ref[i:j]) or "—",
            *values,
            " ".join(ref[j : j + 4]),
        ]


def main():
    ref = words(Path("reference.txt").read_text())
    if len(ref) != 2305:
        raise ValueError("Unexpected reference length")
    models = {}
    with open("results.csv", "w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["Model", "Substitutions", "Deletions", "Insertions", "Errors", "WER"]
        )
        for name, label in [
            ("large", "Whisper Large v3"),
            ("tiny", "TinyASR"),
            ("turbo", "Whisper Large v3 Turbo"),
        ]:
            models[label], stats = compare(ref, speech(name))
            writer.writerow([label, *stats])
        _, stats = compare(ref, speech("turbo", skip_pause=True))
        writer.writerow(["Turbo excluding segment at 05:32", *stats])
    print(Path("results.csv").read_text())
    with open("comparison.tsv", "w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["Word", "Before", "Reference", *models, "After"])
        writer.writerows(differences(ref, models))


if __name__ == "__main__":
    main()
