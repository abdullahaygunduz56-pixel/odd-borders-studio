#!/bin/bash
cd /home/user/oddborders
uret_bir(){ MOTOR_IS=3 python3 uret.py odd11/$1.json odd11/$1.mp4 > odd11/$1.log 2>&1; echo "$1 $?"; }
export -f uret_bir
ls odd11/*.json | xargs -n1 basename | sed 's/.json//' | xargs -P 2 -I{} bash -c 'uret_bir {}'
