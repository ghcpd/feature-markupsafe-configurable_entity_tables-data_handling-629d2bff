import argparse
import subprocess
import sys

# Benchmark profiles – each entry is (display_name, setup_expression).
_BENCH_CASES: list[tuple[str, str]] = [
    ("short escape", '"<strong>Hello, World!</strong>"'),
    ("long escape", '"Hello, World!" * 1000'),
    ("short plain", '"Hello, World!"'),
    ("long plain", '"Hello, World!" * 1000'),
    ("long suffix", '"<strong>Hello, World!</strong>" + "x" * 100_000'),
]

# Escape implementations to benchmark.
_ESCAPE_BACKENDS = ("native", "speedups")

# Entity modes supported by the native backend.
_ENTITY_MODES = ("numeric", "named")


def _build_setup(mod: str, expr: str, entity_mode: str | None = None) -> str:
    """Build the ``-s`` (setup) string for a single ``pyperf timeit`` run.

    When *entity_mode* is given the native backend is always used so that
    the configurable entity table is exercised.
    """
    lines = ["import markupsafe"]

    if entity_mode is not None:
        # Entity-mode benchmarks always use the native table-driven path.
        lines.append(
            f"from markupsafe._native import _make_escape_inner, "
            f"{'NAMED_ESCAPE_ENTITIES' if entity_mode == 'named' else 'ESCAPE_ENTITIES'}"
        )
        table_name = (
            "NAMED_ESCAPE_ENTITIES" if entity_mode == "named" else "ESCAPE_ENTITIES"
        )
        lines.append(
            f"markupsafe._escape_inner = _make_escape_inner({table_name})"
        )
    else:
        lines.append(f"from markupsafe._{mod} import _escape_inner")
        lines.append("markupsafe._escape_inner = _escape_inner")

    lines.append("from markupsafe import escape")
    lines.append(f"s = {expr}")
    return "\n".join(lines)


def run_backend_benchmarks() -> None:
    """Run benchmarks comparing native vs speedups backends."""
    for name, expr in _BENCH_CASES:
        for mod in _ESCAPE_BACKENDS:
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pyperf",
                    "timeit",
                    "--name",
                    f"{name} {mod}",
                    "-s",
                    _build_setup(mod, expr),
                    "escape(s)",
                ]
            )


def run_entity_mode_benchmarks() -> None:
    """Run benchmarks comparing numeric vs named entity encoding modes."""
    for name, expr in _BENCH_CASES:
        for mode in _ENTITY_MODES:
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pyperf",
                    "timeit",
                    "--name",
                    f"{name} entity:{mode}",
                    "-s",
                    _build_setup("native", expr, entity_mode=mode),
                    "escape(s)",
                ]
            )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run MarkupSafe escape benchmarks."
    )
    parser.add_argument(
        "--mode",
        choices=["backend", "entity", "all"],
        default="all",
        help=(
            "Which benchmark suite to run: 'backend' compares native vs "
            "speedups, 'entity' compares numeric vs named entity modes, "
            "'all' runs both (default)."
        ),
    )
    args = parser.parse_args()

    if args.mode in ("backend", "all"):
        run_backend_benchmarks()

    if args.mode in ("entity", "all"):
        run_entity_mode_benchmarks()


if __name__ == "__main__":
    main()
