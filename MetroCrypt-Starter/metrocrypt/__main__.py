from sys import argv

from .sim.cli import main


if __name__ == "__main__":
    args = argv[1:]
    raise SystemExit(main(args[1:] if args[:1] == ["passport"] else args))
