"""Check conditional Lean proofs in a fresh directory using the archived data."""

import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "verification" / "exceptions.tsv"
MODULES = (
    "PancakeAudit", "Prefix", "Packing", "Transfer", "Stationary", "Archive",
    "Residual", "Records", "Facing", "AfterSaturation", "ArchiveBridge",
    "Internal", "Endgame", "Placement", "Detours", "InterfaceModels",
)
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def archive_source():
    sizes = {"F": 8, "A": 11, "B12": 101, "B3": 14}
    words = {name: [] for name in sizes}
    with ARCHIVE.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file, delimiter="\t")
        if next(reader, None) != ["case", "family"]:
            raise SystemExit("Unexpected exception archive header.")
        for name, word in reader:
            if name not in sizes or not re.fullmatch(r"[a-z]+(?:\|[a-z]+)*", word):
                raise SystemExit(f"Invalid exception at line {reader.line_num}.")
            words[name].append(word)
    source = ["import Std", "namespace PancakeAudit.Residual"]
    for name, group in words.items():
        if len(group) != sizes[name] or group != sorted(set(group)):
            raise SystemExit(f"Check the size, uniqueness and order of group {name}.")
        source.append(f"def archive{name} : List String := " + json.dumps(group, indent=2))
    return "\n".join([*source, "end PancakeAudit.Residual", ""])


def run(command, folder, env):
    result = subprocess.run(command, cwd=folder, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode or "warning:" in result.stdout or "sorryAx" in result.stdout:
        raise SystemExit(result.stdout or f"Lean failed with status {result.returncode}.")
    return result.stdout


def main():
    lean = shutil.which("lean")
    if not lean:
        raise SystemExit("Install Lean 4.19.0 or elan and put lean on PATH.")
    lean = os.path.abspath(lean)  # Keep the name of the elan proxy.
    toolchain = (HERE / "lean-toolchain").read_text().strip()
    if {p.stem for p in HERE.glob("*.lean")} != set(MODULES) - {"Archive"}:
        raise SystemExit("The Lean file list differs from the manifest.")
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory).resolve()
        env = dict(os.environ, LEAN_PATH=str(folder), ELAN_TOOLCHAIN=toolchain)
        version = run([lean, "--version"], folder, env).strip()
        if "version " + toolchain.split(":v")[1] + "," not in version:
            raise SystemExit(f"Expected {toolchain}, found {version}.")
        print(version, flush=True)
        (folder / "Archive.lean").write_text(archive_source(), encoding="utf-8")
        total = 0
        for module in MODULES:
            source = folder / (module + ".lean")
            if module != "Archive":
                shutil.copyfile(HERE / source.name, source)
            output = run([lean, "-DwarningAsError=true", "-o", module + ".olean",
                          source.name], folder, env)
            expected = source.read_text(encoding="utf-8").count("#print axioms ")
            reports = re.findall(r"depends on axioms: \[([^\]]*)\]", output)
            count = len(reports) + output.count("does not depend on any axioms")
            if (module != "Archive" and not expected) or count != expected:
                raise SystemExit(f"Missing axiom report in {module}.\n{output}")
            for report in reports:
                unexpected = {item.strip() for item in report.split(",")} - ALLOWED
                if unexpected:
                    raise SystemExit(f"Unexpected axioms in {module}: {unexpected}")
            total += count
            print(f"{module:<20} OK", flush=True)
        print(f"Checked {len(MODULES)} modules including generated Archive, "
              f"{total} axiom reports. These proofs cover selected implications.")


if __name__ == "__main__":
    main()
