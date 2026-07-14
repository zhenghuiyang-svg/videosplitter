"""Write SplitMetadata to disk as JSON, with the project's standard layout."""

from __future__ import annotations

from pathlib import Path

from videosplitter.config import OutputConfig
from videosplitter.models import SplitMetadata


def write_split_metadata(
    metadata: SplitMetadata,
    output_dir: str,
    base_name: str,
    *,
    output_config: OutputConfig | None = None,
) -> Path:
    """Write metadata JSON to ``output_dir``. Returns the path written."""
    output_config = output_config or OutputConfig()
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    fname = output_config.metadata_filename.format(base=base_name)
    target = out / fname
    metadata.to_json_file(str(target))
    return target
