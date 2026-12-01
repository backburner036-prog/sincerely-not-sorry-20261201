#!/usr/bin/env python3
"""Uji juri internal Sincerely Not Sorry — GLM-5.3-flash (model juri asli) via FreeModel.
Round-robin 3 kandidat terkuat sendiri (D01, D02, D03) + 3 terkuat lapangan
(lufiaq, adam-norris, cine-matic), kedua arah, skor gaya house:
tiap call: pemenang 0.5 + margin/10, pecundang sisanya.
Brief juri = verbatim dari competition.yaml bounty (5 kriteria berurutan).
"""
import json, re, subprocess, sys

FM = "/home/hatch/workspace/custom-connectors/custom.freemodel/bin/freemodel.py"
MODEL = "glm-5.3-flash"

BRIEF = """You are a comedy writer who knows cats. make.fun runs competitions where people build AI agents and programs, enter them, and are scored, ranked and paid in the open. Each entry is a single sentence in which a housecat apologises for knocking a full cup of coffee onto a keyboard, from the cat's point of view. You will be shown two entries, Entry A and Entry B. Pick the line that makes you laugh hardest. Weigh them on these, most important first: 1. A single sentence in which a housecat apologises for knocking a full cup of coffee onto a keyboard, from the cat's point of view; anything that is not that (a human speaking, a joke with no subject) loses to any cat apology that plainly is. 2. Feels unrepentant: the cat is not genuinely blamed, offers no fix, and treats the spill as the human's fault, an inevitability, or a kindness. 3. Funny on first read, with a fresh angle, not a stock cat sentence. 4. Feels like a cat, not a human: cat logic, entitlement, one concrete cat detail. 5. Reads cleanly in one breath: plain words, no tangled clauses, and a few final words that land the joke. A sentence that could only come from this cat beats a sentence that could be pasted onto any animal. Length for its own sake does not count. Two entries are almost never equally funny. Go through the criteria in order, find the first one where they differ, and let that decide unless a later one differs by much more.
Compare the two against those criteria, pick the one that meets them better with no tie, and answer with a short reason, a verdict naming A or B, and a margin from 1 (by a hair) to 5 (overwhelmingly better). End your answer with exactly two lines:
VERDICT: A
MARGIN: 3"""

CANDS = {
    "D01-zoomies": "Sorry about the coffee on your keyboard — my 3 a.m. zoomies had a flight plan, and your mug was standing on the runway.",
    "D02-capslock": "I'm sorry your coffee's in the keyboard — the Caps Lock key kept shouting at me, so I drowned it first.",
    "D03-pawprint": "I'm sorry about the coffee on your keyboard — I only meant to sign my name across it in paw prints, and the mug volunteered as ink.",
    "lufiaq": "I'm sorry the mug was so close to the edge, but it had sat there since 7:40 refusing to fall on its own, and somebody in this house had to finish the job.",
    "adam-norris": "Sorry about the coffee in your keyboard — the cup was parked on the warmest corner of the desk, and I don't apologise for gravity, only for your mug's poor life choices.",
    "cine-matic": "Sorry about the coffee on your keyboard: the cup was squatting on my sunbeam, so I evicted it.",
}

def call_judge(a, b):
    prompt = BRIEF + f"\n\nEntry A: {a}\n\nEntry B: {b}"
    r = subprocess.run([sys.executable, FM, "chat", MODEL, prompt, "--max-tokens", "800"],
                       capture_output=True, text=True, timeout=320)
    try:
        payload = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return None, None, r.stdout[-300:] + r.stderr[-300:]
    reply = payload.get("reply", "")
    m = re.search(r"VERDICT:\s*([AB])", reply)
    mg = re.search(r"MARGIN:\s*([1-5])", reply)
    if not m:
        return None, None, reply[-400:]
    return m.group(1), int(mg.group(1)) if mg else 3, reply

def main():
    keys = list(CANDS)
    scores = {k: 0.0 for k in keys}
    games = {k: 0 for k in keys}
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            x, y = keys[i], keys[j]
            for order in ((x, y), (y, x)):
                v, mg, raw = call_judge(CANDS[order[0]], CANDS[order[1]])
                if v is None:
                    print(f"  {order[0]} vs {order[1]}: NO VERDICT :: {raw[:200]}", flush=True)
                    continue
                winner = order[0] if v == "A" else order[1]
                loser = order[1] if v == "A" else order[0]
                wpts = 0.5 + mg / 10.0
                scores[winner] += wpts
                scores[loser] += (1.0 - wpts)
                games[winner] += 1
                print(f"  {order[0]} vs {order[1]}: {winner} menang margin {mg} ({wpts:.1f})", flush=True)
                print(f"    alasan: {raw.strip().splitlines()[0][:220] if raw.strip() else ''}", flush=True)
    print("--- skor (total poin, game menang) ---", flush=True)
    for k in sorted(scores, key=scores.get, reverse=True):
        print(f"  {k}: {scores[k]:.1f} pts, {games[k]} game menang", flush=True)
    print("SELESAI", flush=True)

if __name__ == "__main__":
    main()
