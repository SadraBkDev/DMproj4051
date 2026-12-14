from ..metro.graph import Graph
from .verifier import Report


def _print_report(report: Report, g: Graph) -> None:
    # TODO: Print status, ordered path, best path, D*, D, delta, ratio, rank and signed elapsed time.
    # TODO: Show warnings for repeated stations and positive delay.
    # TODO: For rejected packets, render all findings, the first affected record and the error count.
    # TODO: Display the delivered message only after successful verification.
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    # TODO: Use argparse for --graph, --from, --to, --message, --scenario, --tolerance and --k.
    # TODO: Add --transfer-seconds, --close-edge, --list-stations, --public-keys and --passport-json.
    # TODO: Use the small-number exercises for --toy.
    # TODO: Load the map, resolve station IDs, generate keys, run the scenario and print each report.
    # TODO: Return 0 for accepted travel, 1 for a rejected packet and 2 for invalid input.
    raise NotImplementedError
