"""Where things are. STUDIO = this part of the repository, SKILL = the whole repository (the editor), HOME = your private folder: styles, assets, references, videos, settings, downloads.
HOME comes from RETOOK_HOME, else from the file studio/.home (written by setup.sh --home <folder>), else ~/retook-videos if an older setup made it, else private/ in this repository, which git ignores."""
import os
STUDIO = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); SKILL = os.path.dirname(STUDIO); _f = os.path.join(STUDIO, ".home")
_old = os.path.expanduser("~/retook-videos"); HOME = os.path.realpath(os.path.expanduser(os.environ.get("RETOOK_HOME") or (open(_f).read().strip() if os.path.exists(_f) else "") or (_old if os.path.isdir(_old + "/projects") else os.path.join(SKILL, "private"))))
PROJECTS, MODELS = os.path.join(HOME, "projects"), os.path.join(HOME, "models")


def sounds():
    """the sound list: the one get.py measured on this computer, else the one in the repository"""
    own = os.path.join(HOME, "sounds", "manifest.json"); return own if os.path.exists(own) else os.path.join(STUDIO, "sounds", "manifest.json")


def project(name):
    """projects/<name>, or the folder itself when it is a path that exists"""
    return name if os.path.isabs(name) or os.path.isdir(name) else os.path.join(HOME, name if name.startswith("projects/") else os.path.join("projects", name))
