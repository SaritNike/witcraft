import argparse


def main():
    # TODO
    parser = argparse.ArgumentParser(
        prog="witcraft", description="Python to WASM Compiler"
    )
    args = parser.parse_args()
    print(args)


if __name__ == "__main__":
    main()
