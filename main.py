"""Cat's Out-of-Office: writes the cat's one-line auto-reply to entry.txt."""

import os
import tempfile
from pathlib import Path

LINE = (
    "I am out of office until my human returns: the inbox is being sat on, "
    "the red dot is still at large, and urgent matters will be knocked off "
    "the desk in order of arrival."
)

OUTPUT_NAME = "entry.txt"
PAYLOAD = (LINE + "\n").encode("utf-8")


def main() -> None:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / OUTPUT_NAME
    # Write atomically via a temp file in the same directory, then replace,
    # so a crash mid-write never leaves a truncated entry.txt behind.
    # Set the final mode on the temp file before the replace so the
    # published file is never briefly visible with mkstemp's 0600 mode.
    fd, tmp_name = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as tmp:
            tmp.write(PAYLOAD)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise
    # Read back and validate byte-for-byte so a bad write fails loudly
    # instead of silently shipping a corrupt entry.
    written = target.read_bytes()
    if written != PAYLOAD:
        raise RuntimeError(f"read-back validation failed for {target}: {written!r}")
    print(LINE)


if __name__ == "__main__":
    main()
