# The settings of the studio tools: their Python, models and caches. Loaded by studio/run; use that for every command.
export STUDIO; STUDIO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
export S; S="$(dirname "$STUDIO")"      # the editor itself: the root of this repository
# your private folder: styles, assets, references, videos, settings, downloads. Git ignores it. The same order is in kit/where.py
[ -n "$RETOOK_HOME" ] || { [ -f "$STUDIO/.home" ] && RETOOK_HOME="$(cat "$STUDIO/.home")"; }
[ -n "$RETOOK_HOME" ] || { [ -d "$HOME/retook-videos/projects" ] && RETOOK_HOME="$HOME/retook-videos"; }      # where it was before 2026-12-30
export RETOOK_HOME="${RETOOK_HOME:-$S/private}"
mkdir -p "$RETOOK_HOME/projects" "$RETOOK_HOME/cache"
unalias python3 python pip3 pip 2>/dev/null || true      # a shell alias would win over the PATH line below
export PATH="$RETOOK_HOME/venv/bin:$PATH"
command -v node >/dev/null || export PATH="/opt/homebrew/opt/node@22/bin:$PATH"      # Homebrew installs node@22 without adding it to the PATH
export MEDIA_PY="$RETOOK_HOME/venv/bin/python" MLXW_PY="$RETOOK_HOME/venv/bin/python" WHISPER="$RETOOK_HOME/venv/bin/whisper"
export MATTE_VENV="$RETOOK_HOME/venvs/matte" LOOKS_VENV="$RETOOK_HOME/venvs/looks" AUDIOQA_VENV="$RETOOK_HOME/venvs/audioqa"
export CAPTIONS_VENV="$RETOOK_HOME/venvs/captions" DF_VENV="$RETOOK_HOME/venvs/denoise"
export GHOST_MATTE_CACHE="$RETOOK_HOME/cache/matte" GHOST_AUDIOQA_CACHE="$RETOOK_HOME/cache/audioqa"
export npm_config_cache="$RETOOK_HOME/cache/npm" npm_config_update_notifier=false
# your preferences live in your private folder, so they never end up in a commit
[ -f "$RETOOK_HOME/taste.json" ] || cp "$S/taste.json" "$RETOOK_HOME/taste.json"
export GHOST_TASTE="$RETOOK_HOME/taste.json"
if [ -f "$RETOOK_HOME/people-rules.json" ]; then export BROLL_PEOPLE_RULES="$RETOOK_HOME/people-rules.json"; fi
if [ -f "$RETOOK_HOME/my-env.sh" ]; then source "$RETOOK_HOME/my-env.sh"; fi      # your own additions
