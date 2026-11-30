"""Quando as sessões entram nas páginas geradas (só depois que o git deixa de ignorá-las)."""
import subprocess

import build


def _git(path, *args):
    subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True)


def test_sessions_are_published_only_when_git_does_not_ignore_them(tmp_path):
    assert build.sessions_publishable(tmp_path) is False                  # sem git: conservador
    _git(tmp_path, "init", "-q")
    (tmp_path / ".gitignore").write_text("assets/sessions/\n", encoding="utf-8")
    assert build.sessions_publishable(tmp_path) is False
    assert build.sessions_publishable(tmp_path, preview=True) is True     # prévia local
    (tmp_path / ".gitignore").write_text("", encoding="utf-8")
    assert build.sessions_publishable(tmp_path) is True
