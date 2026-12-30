"""Reproduce every table and figure from the public data: python src/run_all.py"""
import json

import descriptives
import estimation
import figures
from common import RESULTS


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    for module, name in [(descriptives, "descriptives"), (estimation, "estimates")]:
        result = module.run()
        (RESULTS / f"{name}.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
        module.write_tables(result)
    figures.main()
    print("Tables in results/, figures in figures/")


if __name__ == "__main__":
    main()
