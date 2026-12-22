# bash prep.sh <workDir>    cuts <workDir>/raw/<file> into 30 fps frames in <workDir>/c/<clip>/, using clips.txt
# name|file|start|crop (w:h:x:y in source px)|extra filters
prep(){ IFS='|' read -r n f ss crop ex <<<"$1"; sz=''; case $n in phone|school-bag) sz=scale=1080:1420;; esac; mkdir -p c/$n; rm -f c/$n/*.jpg
ffmpeg -v error -y -ss $ss -i raw/$f -t 3.9 -vf "fps=30,crop=$crop,${sz:-scale=1520:1420:flags=lanczos}${ex:+,$ex},unsharp=5:5:0.4" -frames:v 112 -q:v 2 c/$n/%04d.jpg; echo $n $(ls c/$n | wc -l); }
export -f prep
[ -n "$1" ] && { L="$(cd "$(dirname "$0")" && pwd)/clips.txt"; cd "$1"; tr '\n' '\0' < "$L" | xargs -0 -P 3 -I{} bash -c 'prep "{}"'; }
