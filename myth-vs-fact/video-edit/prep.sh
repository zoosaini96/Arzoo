#!/bin/bash
# usage: prep.sh WORK UPLOADS   decode camera clips to matched SDR frames
W=$1 U=$2; cd $W/m
HDR="zscale=t=linear:npl=400,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.6:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
for f in $U/*.mov; do n=$(basename $f .mov); v="$HDR"; [[ $n == *4593 ]] && v="eq=gamma=1.28:contrast=1.04:saturation=0.97"
 (ffmpeg -v error -y -i $f -an -vf "$v,fps=30,scale=1080:1920:in_color_matrix=bt709,unsharp=5:5:0.35" -pix_fmt bgr24 -f rawvideo $n.bgr) & done
wait
mkdir -p br/look; ffmpeg -v error -y -i $U/984dad9d-IMG_4593.mov -an -vf "eq=gamma=1.28:contrast=1.04:saturation=0.97,fps=30,scale=720:-2" -q:v 2 br/look/%04d.jpg
