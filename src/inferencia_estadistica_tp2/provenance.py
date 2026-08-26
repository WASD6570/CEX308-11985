"""Byte-level provenance for immutable local inputs."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path


@dataclass(frozen=True)
class SourceFingerprint:
    path: str
    sha256: str
    size_bytes: int


def fingerprint(path: Path, *, project_root: Path | None = None) -> SourceFingerprint:
    """Return stable source identity without modifying the input."""
    path = path.resolve()
    root = (project_root or Path(__file__).parents[2]).resolve()
    relative = path.relative_to(root).as_posix()
    digest = sha256(path.read_bytes()).hexdigest()
    return SourceFingerprint(path=relative, sha256=digest, size_bytes=path.stat().st_size)
