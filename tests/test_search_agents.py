"""Exercise catalog lookup using the checked-in bilingual records."""

import json
import os
import subprocess
import sys

import pytest

from scripts.search_agents import CATALOG, main


def test_filters_require_all_tools_and_terms(capsys):
    main(
        [
            "POWER",
            "--tool",
            "power-tree",
            "loop",
            "--tool",
            "thermal-design",
            "--kind",
            "review",
            "--domain",
            "power",
            "--json",
        ]
    )
    matches = json.loads(capsys.readouterr().out)
    assert [item["id"] for item in matches] == [
        "power-design-review",
        "power-design-review-zh",
    ]


def test_search_chinese_records_with_fullwidth_text(capsys):
    main(["ＢＭＳ", "硬件", "--lang", "zh", "--domain", "power", "--limit", "1"])
    output = capsys.readouterr().out
    assert "bms-hardware-engineer-zh" in output
    assert "hardware-agency-agents-cn/" in output


def test_no_results_and_invalid_limit(capsys):
    main(["no_such_skill_000", "--json"])
    assert json.loads(capsys.readouterr().out) == []
    with pytest.raises(SystemExit) as err:
        main(["--limit", "0"])
    assert err.value.code == 2


def test_cli_preserves_record_order_outside_checkout(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            str(CATALOG.parents[1] / "scripts" / "search_agents.py"),
            "--limit",
            "2",
            "--json",
        ],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    assert (
        json.loads(result.stdout)
        == json.loads(CATALOG.read_text(encoding="utf-8"))["agents"][:2]
    )
