#!/usr/bin/env bash
cd "$(dirname "$0")/.." || exit 1
export HF_HOME=/root/tts/hf
/root/tts/.venv/bin/python build/vo_cb.py >> cache/vo.log 2>&1
echo "VO EXIT $?" >> cache/vo.log
rm -f plan/words_passages.json        # relabel re-splits the fresh passage file
/root/tts/.venv/bin/python build/vo_pick.py >> cache/vo.log 2>&1
echo "PICK EXIT $?" >> cache/vo.log
python3 build/relabel.py >> cache/vo.log 2>&1
echo "RELABEL EXIT $?" >> cache/vo.log
