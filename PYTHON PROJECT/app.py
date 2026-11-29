"""AI Code Explanation Notebook — launcher."""
import argparse
from notebook_app.cli import run_cli
from notebook_app.gui import run_gui

def main():
    parser = argparse.ArgumentParser(description="AI Code Explanation Notebook")
    parser.add_argument("--cli", action="store_true", help="Launch the terminal interface")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        try:
            run_gui()
        except Exception as exc:
            print(f"GUI could not start ({exc}). Starting terminal mode instead.")
            run_cli()

if __name__ == "__main__":
    main()
