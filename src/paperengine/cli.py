import argparse

from paperengine import __version__


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="paperengine",
        description="An automated research-to-video generation engine.",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.parse_args()
    parser.print_help()


if __name__ == "__main__":
    main()
