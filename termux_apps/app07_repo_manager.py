"""App 7 - See the state of every Git project in a folder at a glance.

    python app07_repo_manager.py ~/projects            show the state
    python app07_repo_manager.py ~/projects --fetch    ask GitHub for news first

It only looks. Committing and pushing stay in your hands.
"""
import argparse
import subprocess
from pathlib import Path


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)
    return r.stdout.strip() if r.returncode == 0 else ""


def state(repo):
    changed = len(git(repo, "status", "--porcelain").splitlines())
    counts = git(repo, "rev-list", "--left-right", "--count", "@{upstream}...HEAD").split()
    behind, ahead = map(int, counts) if len(counts) == 2 else (None, None)
    advice = ("commit your changes" if changed else "no remote branch yet" if ahead is None else
              "pull, then push" if ahead and behind else "push" if ahead else
              "pull" if behind else "up to date")
    return {"name": repo.name, "branch": git(repo, "branch", "--show-current") or "(none)",
            "changed": changed, "ahead": ahead, "behind": behind, "advice": advice,
            "last": git(repo, "log", "-1", "--format=%cr: %s")[:50]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args()
    repos = [d.parent for d in sorted(a.folder.glob("*/.git"))]
    for repo in repos:
        if a.fetch:
            git(repo, "fetch", "--quiet")
        s = state(repo)
        print(f"{s['name']:<26}{s['branch']:<10}{s['changed']:>3} changed  {s['advice']:<22}{s['last']}")
    if not repos:
        print("No Git projects directly inside", a.folder)
