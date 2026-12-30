#!/bin/bash
# Set up the studio tools on a Mac with Apple Silicon. Safe to run again: it skips what is already there.
#   git clone https://github.com/semicolon-ma/retook-editor ~/retook-editor
#   bash ~/retook-editor/studio/setup.sh                    about 4 GB, into your private folder ~/retook-editor/private, which git ignores
#   bash ~/retook-editor/studio/setup.sh --home <folder>    your private folder somewhere else: your styles, videos, settings and the downloads go there
#   bash ~/retook-editor/studio/setup.sh --cutout           also the person cut-out (2.4 GB more): needed for the final look of Red Stage
#   bash ~/retook-editor/studio/setup.sh --arabic           also the Arabic speech model (2.4 GB more): better for Darija, needed for podcasts in Arabic
# The options can be combined. Nothing of yours is uploaded. Outside this repository and your private folder it adds: links in ~/.claude, ~/.agents, ~/.codex (with Codex) and ~/.cache/mlxw-turbo,
# the Chrome that renders the videos in ~/.cache/hyperframes, and with --arabic the speech model in ~/.cache/huggingface.
set -euo pipefail
cutout=; arabic=; home=
while [ $# -gt 0 ]; do case "$1" in --cutout) cutout=1;; --arabic) arabic=1;; --home) home="${2:?--home needs a folder}"; shift;; *) echo "unknown option: $1 (known: --home <folder> --cutout --arabic)" >&2; exit 1;; esac; shift; done
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"; R="$(dirname "$D")"; MODEL="mlx-community/whisper-large-v3-turbo"
say() { printf '\n== %s\n' "$*"; }
stop() { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }

say "1/6 this Mac"
[ "$(uname -s)-$(uname -m)" = "Darwin-arm64" ] || stop "the studio tools need a Mac with Apple Silicon (M1 or newer). The editor itself also runs elsewhere: docs/INSTALL.md."
command -v node >/dev/null || export PATH="/opt/homebrew/opt/node@22/bin:$PATH"      # Homebrew installs node@22 without adding it to the PATH
miss=(); for t in "ffmpeg ffmpeg" "node node@22" "uv uv" "git git"; do command -v "${t%% *}" >/dev/null || miss+=("${t#* }"); done
[ ${#miss[@]} -eq 0 ] || stop "missing tools. Install them with:  brew install ${miss[*]}"
[ "$(node -p 'process.versions.node.split(".")[0]')" -ge 22 ] || stop "Node 22 or newer is needed (this is $(node -v)).  brew install node@22"
if [ -n "$home" ]; then
  mkdir -p "$home"; home="$(cd "$home" && pwd -P)"
  case "$home/" in "$R"/private/) ;; "$R"/*) stop "inside $R only the folder private/ is kept out of git. Choose that one, or a folder somewhere else.";; esac
  printf '%s\n' "$home" > "$D/.home"; export RETOOK_HOME="$home"
fi
RETOOK_HOME="${RETOOK_HOME:-}"; set +u; source "$D/env.sh"; set -u
H="$RETOOK_HOME"; echo "the editor: $R"; "$D/private"

say "2/6 Python packages"
[ -x "$H/venv/bin/python" ] || uv venv --quiet --python 3.11 "$H/venv"
uv pip install --quiet --python "$H/venv/bin/python" -r "$D/requirements.txt"
mkdir -p "$H/cache" "$H/venvs" "$H/models"

say "3/6 speech model (1.6 GB) and the Chrome that renders the videos"
W="$H/models/whisper-turbo-mlx"
[ -s "$W/weights.safetensors" ] || "$H/venv/bin/python" -c "import sys; from huggingface_hub import snapshot_download as d; d(sys.argv[1], local_dir=sys.argv[2], allow_patterns=['config.json', 'weights.safetensors'])" "$MODEL" "$W"
mkdir -p "$HOME/.cache"; [ -e "$HOME/.cache/mlxw-turbo" ] || ln -sfn "$W" "$HOME/.cache/mlxw-turbo"      # where scripts/transcribe.py --backend mlx looks for it
# two small face models (OpenCV Zoo): the podcast clipper finds and recognises people with them
face() { local f="$R/library/models/$2"; [ -s "$f" ] && return
  curl -fsSL --retry 3 -o "$f.part" "https://github.com/opencv/opencv_zoo/raw/main/models/$1/$2" && [ "$(shasum -a 256 "$f.part" | cut -d' ' -f1)" = "$3" ] && mv "$f.part" "$f" || { rm -f "$f.part"; stop "the face model $2 did not download correctly. Run this again in a few minutes."; }; }
mkdir -p "$R/library/models"
face face_detection_yunet face_detection_yunet_2023mar.onnx 8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4
face face_recognition_sface face_recognition_sface_2021dec.onnx 0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79
# the picture sharpener (Real-ESRGAN, BSD licence, 49 MB): the program and its photo model only
E="$H/models/realesrgan"
if ! { [ -x "$E/realesrgan-ncnn-vulkan" ] && [ -s "$E/models/realesrgan-x4plus.bin" ] && [ -s "$E/models/realesrgan-x4plus.param" ]; }; then
  Z="$H/cache/realesrgan.zip"; mkdir -p "$E"
  curl -fsSL --retry 3 -o "$Z" "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-macos.zip" && [ "$(shasum -a 256 "$Z" | cut -d' ' -f1)" = e0ad05580abfeb25f8d8fb55aaf7bedf552c375b5b4d9bd3c8d59764d2cc333a ] \
    && unzip -qo "$Z" realesrgan-ncnn-vulkan 'models/realesrgan-x4plus.bin' 'models/realesrgan-x4plus.param' -d "$E" && chmod u+x "$E/realesrgan-ncnn-vulkan" || { rm -f "$Z"; stop "the picture sharpener did not download correctly. Run this again in a few minutes."; }
  rm -f "$Z"
fi
[ -z "$arabic" ] || "$H/venv/bin/python" -c "import os; from huggingface_hub import hf_hub_download as d; d('handy-computer/cohere-transcribe-arabic-07-2026-gguf', 'cohere-transcribe-arabic-07-2026-Q8_0.gguf', cache_dir=os.path.expanduser('~/.cache/huggingface/hub'))"
"$D/run" '$S/scripts/hf.sh browser ensure' > "$H/cache/setup-chrome.txt" 2>&1 || stop "the renderer's Chrome did not download (see $H/cache/setup-chrome.txt). Run this again in a few minutes."

say "4/6 music, sounds and emoji"
lib() { "$D/run" "python3 \$S/scripts/library_restore.py --licensed-only $1" > "$H/cache/setup$1.txt" 2>&1; }      # keeps what is already there
again() { lib "$1" || { sleep 10; lib "$1"; } || { sleep 20; lib "$1"; }; }
again --sfx-only || stop "the sound effects did not download (see $H/cache/setup--sfx-only.txt). Run this again in a few minutes."
again --music-only & music=$!
perl -e 'alarm 180; exec @ARGV' "$D/run" 'exec python3 -I $S/scripts/emoji_fetch.py' > "$H/cache/setup--emoji-only.txt" 2>&1 & emoji=$!
"$D/run" 'python3 $STUDIO/sounds/get.py' > "$H/cache/setup-sounds.txt" 2>&1 || stop "the studio's sounds did not download (see $H/cache/setup-sounds.txt). Run this again in a few minutes."
cat "$H/cache/setup-sounds.txt"
wait $music || stop "the music did not download (see $H/cache/setup--music-only.txt). Run this again in a few minutes."
later=(); { wait $emoji; } 2>/dev/null || later+=("Some animated emoji did not download, because GitHub was busy. Everything else works; run setup.sh again later to get them.")

say "5/6 make it visible to Claude Code"
link="$HOME/.claude/skills/ghost-editor"; mkdir -p "$HOME/.claude/skills"
if [ ! -e "$link" ]; then ln -sfn "$R" "$link"; fi
if [ "$link" -ef "$R" ]; then echo "ok    $link"; bash "$R/scripts/link_skills.sh"
else later+=("$link already holds another copy of the editor, and Claude Code uses that one. Move it away and run this again to use this one."); fi

say "6/6 check"
if [ -n "$cutout" ]; then PYTHON311="$("$H/venv/bin/python" -c 'import sys; print(sys._base_executable)')" "$D/run" 'bash $S/scripts/setup_matte.sh'; fi
"$D/run" 'bash $S/scripts/doctor.sh' || true
for x in ${later[@]+"${later[@]}"}; do printf '\nNOTE: %s\n' "$x"; done
printf '\nDone. Two "MISS" lines about Gemini are fine: the studio styles do not need it. Only the editor'"'"'s own B-roll checks do, and those send frames to Google.\nOpen Claude Code and say: "edit ~/Downloads/my-video.mov as Red Stage".\n'
