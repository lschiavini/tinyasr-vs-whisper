import json

with open("tiny.txt", "w") as f:
    for l in open("tiny.jsonl"):
        a = json.loads(l)
        if a:
            t = int(a[0]["start"])
            print(f"[{t // 60:02}:{t % 60:02}]", " ".join(w["text"] for w in a), file=f)
