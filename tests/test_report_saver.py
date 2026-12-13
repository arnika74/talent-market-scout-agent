import json
from pathlib import Path

from src.analysis.report_saver import save_market_report


def test_save_market_report():
    sample_brief = {
        "summary": "Sample market brief",
        "hiring_outlook": "Competitive"
    }

    sample_markdown = "# Talent Market Brief\n\nSample report."

    result = save_market_report(sample_brief, sample_markdown)

    json_path = Path(result["json_path"])
    markdown_path = Path(result["markdown_path"])

    assert result["status"] == "saved"
    assert json_path.exists()
    assert markdown_path.exists()

    with open(json_path, encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == sample_brief
    assert markdown_path.read_text(encoding="utf-8") == sample_markdown

    print("REPORT SAVER TEST PASSED!")


if __name__ == "__main__":
    test_save_market_report()