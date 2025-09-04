import argparse, sys, time, subprocess, pathlib

def main():
    p = argparse.ArgumentParser()
    p.add_argument("target", nargs="?", help="Target file to run")
    p.add_argument("--content", help="Path to temp file with code")
    p.add_argument("--stdin", action="store_true", help="Read code from stdin")
    p.add_argument("--retries", type=int, default=3, help="Retry count on failure")
    args, unknown = p.parse_known_args()

    code = None
    if args.content:
        code = pathlib.Path(args.content).read_text(encoding="utf-8")
    elif args.stdin:
        code = sys.stdin.read()
    elif args.target:
        code = pathlib.Path(args.target).read_text(encoding="utf-8")

    if not code:
        print("No code provided", file=sys.stderr)
        sys.exit(1)

    for attempt in range(1, args.retries + 1):
        try:
            exec(compile(code, "<builder_bridge>", "exec"), {})
            return
        except Exception as e:
            print(f"[bridge] Error (attempt {attempt}): {e}", file=sys.stderr)
            time.sleep(1)

    sys.exit(1)

if __name__ == "__main__":
    main()
