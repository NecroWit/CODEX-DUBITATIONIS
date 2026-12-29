"""One Git-backed Forum snapshot. Never switch branches or stage operator files."""

from hashlib import sha256
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import yaml

from knowledge_repository import KnowledgeQuery
from yaml_knowledge_repository import YamlKnowledgeRepository


class GitForum:
    def __init__(self, root: Path, cache: Path, timeout: float = 30):
        self.root = root
        self.cache = cache
        self.timeout = timeout
        self._head = None
        self._snapshot = None

    def _git(self, *args, data=None, index=None):
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
        if index:
            env["GIT_INDEX_FILE"] = str(index)
        result = subprocess.run(
            ["git", *args], cwd=self.root, env=env, input=data,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=self.timeout,
        )
        if result.returncode:
            # Remote diagnostics can contain credentials.
            raise RuntimeError(f"git {args[0]} failed ({result.returncode}). "
                               "Check origin/main, Git credentials and branch permissions.")
        return result.stdout

    def check_origin(self, destination):
        allowed = {prefix + destination.lower() for prefix in
                   ("https://github.com/", "git@github.com:", "ssh://git@github.com/")}
        for options in ((), ("--push",)):
            urls = self._git("remote", "get-url", *options, "--all", "origin").decode().splitlines()
            if len(urls) != 1 or urls[0].lower().rstrip("/").removesuffix(".git") not in allowed:
                raise ValueError("Git origin must match the configured GitHub Forum repository")

    def refresh(self):
        self._git("fetch", "--no-tags", "--no-write-fetch-head", "origin",
                  "refs/heads/main:refs/remotes/origin/main")
        head = self._git("rev-parse", "refs/remotes/origin/main").decode().strip()
        if head == self._head:
            return
        tree = self._git("ls-tree", "-z", head, "Forum/")
        with TemporaryDirectory(dir=self.cache) as folder:
            for entry in tree.split(b"\0"):
                if not entry:
                    continue
                meta, name = entry.split(b"\t", 1)
                if not name.lower().endswith((b".yaml", b".yml")):
                    continue
                mode, kind, oid = meta.decode().split()
                if kind != "blob" or mode not in {"100644", "100755"}:
                    raise ValueError("Unexpected non-file Forum entry")
                path = Path(folder) / (sha256(name).hexdigest() + ".yaml")
                path.write_bytes(self._git("cat-file", "blob", oid))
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
        with TemporaryDirectory(dir=self.cache) as folder:
            index = Path(folder) / "index"
            self._git("read-tree", self._head, index=index)
            blob = self._git("hash-object", "-w", "--stdin", data=raw).decode().strip()
            self._git("update-index", "--add", "--cacheinfo", "100644", blob, path, index=index)
            tree = self._git("write-tree", index=index).decode().strip()
            commit = self._git("commit-tree", tree, "-p", self._head,
                               "-m", "Forum: publish AKF " + blob[:12]).decode().strip()
        self._git("push", "--no-follow-tags", "origin", f"{commit}:refs/heads/main")
        self.refresh()
        if self.find(KnowledgeQuery(record_id=key[0], revision=key[1])) != [payload]:
            raise RuntimeError("Forum write could not be confirmed")
