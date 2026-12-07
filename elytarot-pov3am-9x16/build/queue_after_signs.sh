#!/usr/bin/env bash
# waits for the 3-signs render to finish, then renders this reel (keeps two software-WebGL renders from sharing the CPU)
until grep -q "EXIT" /home/user/Nxtlvl-Social/elytarot-signs-9x16/renders/draft.log 2>/dev/null; do sleep 10; done
bash /home/user/Nxtlvl-Social/elytarot-pov3am-9x16/build/render_draft.sh
