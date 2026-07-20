"""定型文生成ツール エントリポイント。

使用例::

    python main.py TEMPLATE DATA [options]
    python main.py templates/work-report/template.md data/work-report.toml
    python main.py templates/work-report/template.md data/work-report.toml -o output/report.md
"""

from __future__ import annotations

import sys

from template_generator.cli import run

if __name__ == "__main__":
    sys.exit(run())
