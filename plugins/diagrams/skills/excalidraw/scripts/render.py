"""Check and render one or more generated .excalidraw files beside their sources."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

SCRIPTS = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    for source in args.files:
        if source.suffix != ".excalidraw":
            parser.error(f"Expected a .excalidraw file, got {source}")
        report = subprocess.check_output(["jq", "-c", "-f", SCRIPTS / "check_excal.jq", source])
        print(report.decode().strip(), flush=True)
        if any(value is False for value in json.loads(report).values()):
            raise SystemExit(f"Integrity check failed for {source}")

    # Installed skills can be read-only. Reuse npm's cache across invocations.
    with tempfile.TemporaryDirectory(prefix="excalidraw-") as directory:
        work = Path(directory)
        for name in ("package.json", "package-lock.json", "sketch_svg.mjs"):
            shutil.copyfile(SCRIPTS / name, work / name)
        # Only the Virgil font asset is needed from Excalidraw. Skip its React peers.
        subprocess.run(["npm", "ci", "--legacy-peer-deps", "--prefer-offline",
                        "--ignore-scripts", "--no-audit", "--no-fund"], cwd=work, check=True)
        for source in args.files:
            subprocess.run(["node", work / "sketch_svg.mjs", source], check=True)


if __name__ == "__main__":
    main()
