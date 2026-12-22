#!/bin/bash
# cloud: ./hen-gio.sh +3     -> hen 3 phut nua
#        ./hen-gio.sh 09:00  -> hen 9 gio sang moi ngay
export TZ=Asia/Ho_Chi_Minh
case "$1" in
  +[1-9]|+[1-9][0-9]) T=$(date -d "+${1#+} min" +%H:%M) ;;
  [0-2][0-9]:[0-5][0-9]) T=$1 ;;
  *) echo "dung: ./hen-gio.sh +3   hoac   ./hen-gio.sh 09:00"; exit 1 ;;
esac
S="$((10#${T#*:})) $((10#${T%:*})) * * *"
kubectl patch cronjob yolo-lich -p "{\"spec\":{\"schedule\":\"$S\",\"suspend\":false}}" && echo "Bay gio $(date +%T). Lich trien khai: $T moi ngay ($S)"
