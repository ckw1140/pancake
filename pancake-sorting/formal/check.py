"""Replay the SMT-LIB implications in fresh Z3 contexts. No Python packages needed."""

import ctypes as ct
import ctypes.util
from pathlib import Path
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
QUERIES = (
    "01_gain", "02_b3", "03_retreat", "04_phases",
    "05_companion", "06_inverse", "07_incidence", "08_walk",
    "09_b3_center",
)


def library_runner():
    name = ctypes.util.find_library("z3")
    if not name:
        raise SystemExit("Install Z3 on PATH or provide the libz3 shared library.")
    lib = ct.CDLL(name)
    void = ct.c_void_p
    signatures = {
        "Z3_mk_config": (void, []),
        "Z3_mk_context": (void, [void]),
        "Z3_del_config": (None, [void]),
        "Z3_del_context": (None, [void]),
        "Z3_eval_smtlib2_string": (ct.c_char_p, [void, ct.c_char_p]),
        "Z3_get_full_version": (ct.c_char_p, []),
    }
    for symbol, (result, args) in signatures.items():
        fn = getattr(lib, symbol)
        fn.restype, fn.argtypes = result, args
    print("libz3", lib.Z3_get_full_version().decode())

    def run(path):
        config = lib.Z3_mk_config()
        ctx = lib.Z3_mk_context(config)
        lib.Z3_del_config(config)
        try:
            return lib.Z3_eval_smtlib2_string(ctx, path.read_bytes()).decode()
        finally:
            lib.Z3_del_context(ctx)

    return run


def main():
    z3 = shutil.which("z3")
    if z3:
        print(subprocess.check_output([z3, "-version"], text=True).strip())

        def run(path):
            result = subprocess.run(
                [z3, "-smt2", str(path)], capture_output=True, text=True, check=True
            )
            if result.stderr:
                raise SystemExit(result.stderr)
            return result.stdout
    else:
        run = library_runner()

    if {f.stem for f in HERE.glob("*.smt2")} != set(QUERIES):
        raise SystemExit("The SMT file list differs from the manifest.")
    for name in QUERIES:
        answer = run(HERE / (name + ".smt2")).split()
        if answer != ["sat", "unsat"]:
            raise SystemExit(f"{name}: expected sat then unsat, received {answer}")
        print(f"{name:<20} assumptions sat, counterexample unsat")
    print("All local implications passed.")


if __name__ == "__main__":
    main()
