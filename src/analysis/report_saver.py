
import json
from pathlib import Path


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Output directory
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def save_market_report(market_brief: dict, markdown_report: str) -> dict:
    """
    Save the validated market brief as JSON and Markdown files.
    """

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    json_path = OUTPUT_DIR / "market_brief.json"
    markdown_path = OUTPUT_DIR / "market_brief.md"

    # Save JSON report
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            market_brief,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Save Markdown report
    with open(markdown_path, "w", encoding="utf-8") as file:
        file.write(markdown_report)

    return {
        "json_path": str(json_path),
        "markdown_path": str(markdown_path),
        "status": "saved"
    }
