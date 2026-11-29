"""Load versioned prompt files from the configured prompts directory."""

import re
from pathlib import Path


def latest(prompts_dir: Path, name: str) -> str:
    """Return the latest version of a prompt, such as extract_v2."""
    pattern = re.compile(rf"^{re.escape(name)}_v(\d+)\.md$")
    versions = []

    for path in prompts_dir.glob(f"{name}_v*.md"):
        match = pattern.match(path.name)
        if match:
            versions.append((int(match.group(1)), path.stem))

    if not versions:
        raise FileNotFoundError(f"No prompt files found for {name!r} in {prompts_dir}")

    return max(versions)[1]


def read_prompt(prompts_dir: Path, version: str) -> str:
    """Read a prompt using its version name."""
    path = prompts_dir / f"{version}.md"

    if not path.is_file():
        raise FileNotFoundError(f"Prompt file not found: {path}")

    return path.read_text(encoding="utf-8").strip()
