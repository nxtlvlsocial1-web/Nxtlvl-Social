# Flower test

A dahlia opens in 2 seconds: 1080x1920, 30 fps, 60 frames, Blender Cycles. Everything is modelled and animated in `flower.py`; no outside images or models.

    render.ps1        # on the laptop, writes frames2/0000.png to 0059.png
    ffmpeg -framerate 30 -i frames2/%04d.png -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart "Flower test.mp4"
