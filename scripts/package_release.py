import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

DIST = Path("dist")
FILES = ["README.md", "requirements.txt", "Dockerfile"]


def main() -> None:
    version = os.environ["RELEASE_VERSION"]

    # Jenkins keeps files between builds, so an old ZIP could be archived again.
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    info = DIST / "build-info.txt"
    info.write_text(
        f"version: {version}\n"
        f"build: {os.environ['BUILD_NUMBER']}\n"
        f"commit: {os.environ['GIT_COMMIT']}\n",
        encoding="utf-8",
    )

    notes = DIST / "release-notes.md"
    result = subprocess.run(
        [sys.executable, "-m", "src", "--notes"], stdout=subprocess.PIPE, check=True
    )
    notes.write_bytes(result.stdout)

    zip_path = DIST / f"release-planner-{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in [*sorted(Path("src").glob("*.py")), *map(Path, FILES)]:
            archive.write(path)
        archive.write(info, info.name)
        archive.write(notes, notes.name)

    print(f"Created {zip_path}")


if __name__ == "__main__":
    main()
