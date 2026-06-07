from datetime import datetime
from pathlib import Path

_FILENAME_FORMAT = "report_%Y%m%d_%H%M%S.txt"


def write_report(content: str, output_dir: Path) -> Path:
    """Write the report content to a timestamped file under output_dir, returning its path."""
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / datetime.now().strftime(_FILENAME_FORMAT)
    output_path.write_text(content, encoding="utf-8")
    return output_path
