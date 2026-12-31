"""One Git-backed Forum snapshot. Never switch branches or stage operator files."""

from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import yaml

from knowledge_repository import KnowledgeQuery
from yaml_knowledge_repository import YamlKnowledgeRepository


DEFAULT_FORUM_BRANCH = "forum-live"
INDEX_PATH = "Forum.index.yaml"


def _git_reason(stderr: bytes) -> str:
    """Only known diagnostics may reach the UI. Raw URLs can contain credentials."""
    error = stderr.lower()
    reasons = (
        (("couldn't find remote ref",), "Forum branch missing on origin. Check forum.git_branch."),
        (("gh006", "gh013", "protected branch", "repository rule"), "Branch rules rejected the update."),
        (("non-fast-forward", "fetch first", "stale info"), "Remote branch changed. Refresh before retrying."),
        (("publickey",), "SSH key authentication failed."),
        (("host key verification failed",), "SSH host key verification failed."),
        (("403", "permission to ", "write access", "access denied"), "Git server denied access (check account and write permissions)."),
        (("terminal prompts disabled", "interactivity has been disabled", "could not read username",
          "could not read password", "user cancelled", "user canceled"), "Git credentials unavailable or sign-in cancelled."),
        (("401", "authentication failed", "invalid username or token"), "Git authentication failed."),
        (("repository not found",), "Repository unavailable to this account."),
        (("ssl certificate", "certificate verify", "schannel"), "TLS certificate verification failed."),
        (("could not resolve", "failed to connect", "connection reset", "timed out"),
         "Git network connection failed."),
        (("author identity unknown", "unable to auto-detect email"), "Configure Git user.name and user.email."),
        (("cannot lock ref", "index.lock"), "Git reference or index is locked."),
        (("hook declined",), "A Git hook declined the update."),
    )
    for markers, reason in reasons:
        if any(marker.encode() in error for marker in markers):
            return reason
    return "Unclassified Git error. Check the Git console locally."


class GitForum:
    def __init__(self, root: Path, cache: Path, timeout: float = 30, *,
                 branch: str = DEFAULT_FORUM_BRANCH):
        if (not isinstance(branch, str) or branch.lower() == "main"
                or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_-]*(/[A-Za-z0-9_][A-Za-z0-9_-]*)*", branch)):
            raise ValueError("Use a dedicated Forum branch, separate from main.")
        self.branch = branch
        self._remote_ref = f"refs/heads/{branch}"
        self._tracking_ref = f"refs/remotes/origin/{branch}"
        self.root = root
        self.cache = cache
        self.timeout = timeout
        self._head = None
        self._snapshot = None

    def _git(self, *args, data=None, index=None):
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C")
        # Only a confirmed desktop publication may use the configured GUI helper.
        publishing = args[0] == "push"
        if not publishing:
            env["GCM_INTERACTIVE"] = "never"
        if index:
            env["GIT_INDEX_FILE"] = str(index)
        try:
            result = subprocess.run(
                ["git", *args], cwd=self.root, env=env, input=data,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=max(120, self.timeout) if publishing else self.timeout,
            )
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError(f"git {args[0]} timed out. Check origin/{self.branch} before retrying.") from exc
        if result.returncode:
            raise RuntimeError(f"git {args[0]} failed ({result.returncode}). "
                               f"{_git_reason(result.stderr)}")
        return result.stdout

    def check_origin(self, destination):
        allowed = {prefix + destination.lower() for prefix in
                   ("https://github.com/", "git@github.com:", "ssh://git@github.com/")}
        for options in ((), ("--push",)):
            urls = self._git("remote", "get-url", *options, "--all", "origin").decode().splitlines()
            if len(urls) != 1 or urls[0].lower().rstrip("/").removesuffix(".git") not in allowed:
                raise ValueError("Git origin must match the configured GitHub Forum repository")

    def _fetch_head(self):
        self._git("fetch", "--no-tags", "--no-write-fetch-head", "origin",
                  f"{self._remote_ref}:{self._tracking_ref}")
        return self._git("rev-parse", self._tracking_ref).decode().strip()

    def index_snapshot(self):
        head = self._fetch_head()
        entry = self._git("ls-tree", "-z", head, INDEX_PATH)
        raw = None
        if entry:
            mode, kind, oid = entry.split(b"\t", 1)[0].decode().split()
            if mode != "100644" or kind != "blob":
                raise ValueError("Unexpected Forum index entry")
            raw = self._git("cat-file", "blob", oid)
        return head, self._entries(head), raw

    def publish_index(self, expected, raw):
        if self._fetch_head() != expected:
            raise RuntimeError("Forum changed. Refresh before updating the index.")
        self._commit_file(expected, INDEX_PATH, raw, "Forum: update knowledge index")

    def _entries(self, head):
        tree = self._git("ls-tree", "-z", head, "Forum/")
        entries = {}
        for entry in tree.split(b"\0"):
            if not entry:
                continue
            meta, name = entry.split(b"\t", 1)
            if not name.lower().endswith((b".yaml", b".yml")):
                continue
            mode, kind, oid = meta.decode().split()
            if kind != "blob" or mode not in {"100644", "100755"}:
                raise ValueError("Unexpected non-file Forum entry")
            entries[name] = oid
        return entries

    def read_blobs(self, ids):
        """Bound transient memory and process count when building the catalogue."""
        for start in range(0, len(ids), 32):
            batch = ids[start:start + 32]
            data = "".join(oid + "\n" for oid in batch).encode("ascii")
            raw = self._git("cat-file", "--batch", data=data)
            pos = 0
            for oid in batch:
                end = raw.index(b"\n", pos)
                header = raw[pos:end].decode().split()
                if len(header) != 3 or header[:2] != [oid, "blob"]:
                    raise ValueError("Forum record unavailable. Refresh the catalogue.")
                pos = end + 1 + int(header[2])
                yield raw[end + 1:pos]
                pos += 1

    def refresh(self):
        head = self._fetch_head()
        if head == self._head:
            return
        entries = self._entries(head)
        with TemporaryDirectory(dir=self.cache) as folder:
            for name, raw in zip(entries, self.read_blobs(list(entries.values())), strict=True):
                path = Path(folder) / (sha256(name).hexdigest() + ".yaml")
                path.write_bytes(raw)
            snapshot = YamlKnowledgeRepository(Path(folder)).snapshot()
        self._snapshot, self._head = snapshot, head

    def find(self, query: KnowledgeQuery) -> list[str]:
        if self._snapshot is None:
            raise RuntimeError("Refresh Forum before reading")
        return self._snapshot.find(query)

    def publish(self, payload: str) -> None:
        unit = yaml.safe_load(payload)
        key, _, _ = YamlKnowledgeRepository.metadata(unit)
        self.refresh()
        existing = self.find(KnowledgeQuery(record_id=key[0], revision=key[1]))
        if existing == [payload]:
            return
        if existing:
            raise ValueError(f"Conflicting Forum record: {key}")
        raw = payload.encode("utf-8")
        path = f"Forum/{sha256(raw).hexdigest()}.yaml"
        if self._git("ls-tree", self._head, path):
            raise ValueError("Forum path already occupied")
        self._commit_file(self._head, path, raw, "Forum: publish AKF")
        self.refresh()
        if self.find(KnowledgeQuery(record_id=key[0], revision=key[1])) != [payload]:
            raise RuntimeError("Forum write could not be confirmed")

    def _commit_file(self, head, path, raw, message):
        with TemporaryDirectory(dir=self.cache) as folder:
            index = Path(folder) / "index"
            self._git("read-tree", head, index=index)
            blob = self._git("hash-object", "-w", "--stdin", data=raw).decode().strip()
            self._git("update-index", "--add", "--cacheinfo", "100644", blob, path, index=index)
            tree = self._git("write-tree", index=index).decode().strip()
            commit = self._git("commit-tree", tree, "-p", head,
                               "-m", message + " " + blob[:12]).decode().strip()
        self._git("push", "--no-follow-tags", "origin", f"{commit}:{self._remote_ref}")
