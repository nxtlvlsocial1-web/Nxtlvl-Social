#!/usr/bin/env bash
# finish.sh IN OUT: the last touch on a frame: a soft halo round the lights, a little more colour, fine grain, darker corners
ffmpeg -v error -y -i "$1" -filter_complex "[0:v]format=gbrp,split=3[a][b][c];[b]curves=all='0/0 0.62/0 1/1',gblur=sigma=9[b1];[c]curves=all='0/0 0.55/0 1/1',gblur=sigma=46[c1];[a][b1]blend=all_mode=screen:all_opacity=0.50[d];[d][c1]blend=all_mode=screen:all_opacity=0.60,eq=saturation=1.16:contrast=1.06:gamma=1.04,vignette=PI/15,noise=alls=3:allf=t" -frames:v 1 "$2"
