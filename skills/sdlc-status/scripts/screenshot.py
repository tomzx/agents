#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "playwright",
#     "structlog",
# ]
# ///
"""Screenshot an HTML file or URL at one or more viewport widths."""

import argparse
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import structlog
from playwright.sync_api import sync_playwright

DEFAULT_WIDTHS = "375,390,414,768,1024,1280"
DEVICE_SCALE = 2


def resolve_target(target: str) -> str:
    path = Path(target)
    if path.exists() and path.is_file():
        return path.resolve().as_uri()
    if target.startswith(("http://", "https://", "file://")):
        return target
    raise FileNotFoundError(f"Target is not an existing file or URL: {target}")


def find_blood_browser() -> list[str]:
    exe = os.environ.get("BLOOD_BROWSER_BIN") or shutil.which("blood-browser")
    if exe:
        return [exe]
    npx = shutil.which("npx")
    if npx:
        return [npx, "-y", "@context-dot-dev/blood-browser"]
    raise RuntimeError(
        "blood-browser not found; install it or make npx available",
    )


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for_cdp(cdp_url: str, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(
                f"{cdp_url}/json/version", timeout=0.5
            ) as response:
                response.read()
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("Blood Browser did not start")


def stop_process_group(proc: subprocess.Popen[bytes]) -> None:
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def main() -> None:
    import logging

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_log_level,
            structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    logging.basicConfig(format="%(message)s", level=logging.INFO, stream=sys.stderr)
    log = structlog.get_logger()

    parser = argparse.ArgumentParser(
        description="Screenshot an HTML file or URL at given viewport widths."
    )
    parser.add_argument("target", help="Path to HTML file or http(s)/file URL")
    parser.add_argument(
        "-o", "--output-dir", default=".", help="Directory to write PNGs (default: cwd)"
    )
    parser.add_argument(
        "--widths",
        default=DEFAULT_WIDTHS,
        help=f"Comma-separated viewport widths in px (default: {DEFAULT_WIDTHS})",
    )
    parser.add_argument(
        "--full-page", action="store_true", help="Capture the full scrollable page"
    )
    parser.add_argument(
        "--height", type=int, default=900, help="Viewport height in px (default: 900)"
    )
    parser.add_argument(
        "--selector", help="Screenshot only this CSS selector instead of the viewport"
    )
    parser.add_argument(
        "--stem", help="Output filename stem (default: derived from target)"
    )
    args = parser.parse_args()

    url = resolve_target(args.target)
    widths = [int(w.strip()) for w in args.widths.split(",") if w.strip()]
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = args.stem or Path(args.target).stem

    port = free_port()
    server = subprocess.Popen(
        [*find_blood_browser(), "serve", "--cdp", "--port", str(port)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    cdp_url = f"http://127.0.0.1:{port}"
    try:
        wait_for_cdp(cdp_url)
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(cdp_url)
            log.info("browser_launched", port=port)
            try:
                for width in widths:
                    context = browser.new_context(
                        viewport={"width": width, "height": args.height},
                        device_scale_factor=DEVICE_SCALE,
                    )
                    page = context.new_page()
                    page.goto(url, wait_until="networkidle")
                    page.wait_for_timeout(200)

                    if args.selector:
                        el = page.query_selector(args.selector)
                        if not el:
                            log.warning(
                                "selector_not_found",
                                selector=args.selector,
                                width=width,
                            )
                            context.close()
                            continue
                        out = out_dir / f"{stem}-{width}.png"
                        el.screenshot(path=str(out))
                    else:
                        out = out_dir / f"{stem}-{width}.png"
                        page.screenshot(path=str(out), full_page=args.full_page)

                    log.info(
                        "screenshot_written",
                        path=str(out),
                        width=width,
                        height=args.height,
                    )
                    context.close()
            finally:
                browser.close()
    finally:
        stop_process_group(server)
    log.info("done", count=len(widths), out_dir=str(out_dir))


if __name__ == "__main__":
    main()
