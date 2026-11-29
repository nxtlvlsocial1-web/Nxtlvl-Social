# Colibri reel: voiceover added (Instagram Reels, 9:16, 37.5 s)

Owner's reel (src/kimi.mp4: a ghost mascot, burned-in word-by-word captions, music, no voice). Owner: "add voiceover in
this aligned with caption and also generate automation and caption". The picture is untouched; a voice was added and the
reel's own soundtrack is kept under it (lowered 7 dB, ducked under the voice).

Build: plan/captions.json (every caption phrase and the second it lights up, read off the frames 5 times a second; the
0-3.5 s hook and the CTA read the on-screen text), build/vo_align.py (Kokoro af_heart, each sentence read whole, split at
the caption phrases on Kokoro's own word timings, each phrase placed on its caption's frame, stretched with rubberband
only where needed, pitch kept), build/mix.py. Check: a Whisper pass on the final mix hears every line as written, and every
phrase starts within about 0.1 s of its caption.

## Voiceover (as aligned)

| Time | Line |
|---|---|
| 0.3 | 2.8 trillion parameters, on your PC. No server. (on-screen hook) |
| 3.6 | It's a free repo called Colibri. |
| 5.0 | It runs DeepSeek, Qwen and Kimi K3. |
| 7.8 | Some models need just 8 gigs of RAM. |
| 10.1 | The trick? |
| 10.8 | These models are made of tiny experts, and only a few fire on each word. |
| 15.1 | So Colibri keeps the core in RAM, the rest on your SSD, and pulls in only the experts each word needs. |
| 21.5 | Where they sit changes the speed. Never the answer. |
| 24.4 | DeepSeek V4 Flash, 16 gigs. Kimi K3, 32. Qwen's coder, just 8. |
| 28.8 | Windows, Mac or Linux. One file checks your PC and picks the model for you. |
| 33.8 | Comment Colibri, and I'll send you the repo. (CTA) |

## Fact check (github.com/JustVugg/colibri README, read 2026-11-28)

- Real repo: Apache-2.0, about 54k stars, "Tiny engine, immense model. colibri runs very large open models on the machine
  you already have." Pure C, no GPU required. Each model keeps its own licence (Kimi K3 has Moonshot's licence).
- Kimi K3 is 2.8T parameters (Moonshot's model card). It runs locally; the app opens a chat on your own machine
  (127.0.0.1), not a cloud server.
- 8 GB of RAM is the README's minimum ("8 GB of RAM at the very least, 16 GB or more is better"), and Qwen3-Coder's.
  **The on-screen graphic at 8.6 s says "5 GB": that number is not in the README. The caption and voice say 8. Fix the
  graphic to "8 GB" before posting if you can.**
- The tiny-experts, core-in-RAM, rest-on-SSD, "changes the speed, not the answer" explanation matches the README.
- RAM table (minimum / to run as measured): Qwen3-Coder 8 / 18 GB, DeepSeek V4 Flash 16 / 32 GB, Kimi K3 32 / 64 GB.
- One file: START-HERE.bat (Windows) or start-here.sh (Mac/Linux) checks RAM, disk, CPU and GPU and recommends a model.
- Not said in the reel but true: the giant models stream from the SSD and are slow (DeepSeek V4 Flash about 1 token/s,
  Kimi K3 about 9 s per token, a 1.56 TB download). The description says so honestly.

## Post description (ready to paste)

```
Comment "COLIBRI" and I'll send you the repo.

Kimi K3 has 2.8 trillion parameters. This free, open-source repo runs it on your own PC, no cloud.

Colibri runs DeepSeek, Qwen and Kimi K3 locally. The smallest models start at 8 GB of RAM.

How it works:
1. These models are made of tiny experts, and only a few fire on each word
2. Colibri keeps the core in RAM and the rest on your SSD
3. It pulls in only the experts each word needs
4. Where they sit changes the speed, never the answer

RAM you need, at minimum: Qwen3-Coder 8 GB, DeepSeek V4 Flash 16 GB, Kimi K3 32 GB.

Windows, Mac or Linux. One file checks your PC and picks the model for you.

Honest note: the small models run at a usable speed. The giant ones read from your SSD and are slow, so a fast NVMe drive helps.

Send this to the friend paying for an AI subscription every month.

#localai #opensource #kimik3 #deepseek #aitools
run ai locally, local llm, run llm on pc, colibri github, kimi k3, deepseek v4 flash, qwen3 coder, run ai without gpu, offline ai, open source ai
```

## Auto-DM for COLIBRI (link and setup only)

```
https://github.com/JustVugg/colibri

Windows:
1. On the page click Code, then Download ZIP, and unzip it.
2. Double-click START-HERE.bat
3. Press Enter to accept the model it picks for your PC.

Mac or Linux:
1. Mac: run xcode-select --install, then brew install libomp git python
   Linux: run sudo apt install git python3 build-essential
2. git clone https://github.com/JustVugg/colibri
3. cd colibri
4. ./start-here.sh
5. Press Enter to accept the model it picks for your PC.
```

Notes:
- When posting: turn on the "AI label" (Advanced settings); the voiceover is synthetic.
- The music is the reel's own soundtrack, unchanged; add its credit if it needs one.
- Star count from the badge on 2026-11-28 (about 54k); recheck on posting day.
