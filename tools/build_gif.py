"""Films docs/index.html with headless Chrome or Edge into docs/replay.gif. Needs Pillow: python -m pip install pillow

    python tools/build_gif.py            the timelapse, with the biggest moments
    python tools/build_gif.py --future   docs/future.gif: one future with dice, no players
    python tools/build_gif.py --card     only docs/preview.png, a picture of the futures page
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

from gamelog import ROOT, all_games

W, H, SMALL, PER_SHEET, COLOURS, MOST = 1200, 750, (800, 500), 3, 128, 42
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            "google-chrome", "chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
FUTURE, YEARS = 1089, (2027, 2044, 2046, 2050, 2051, 2069, 2119, 2121, 2130, 2141, 2143, 2146, 2150, 2156, 2158, 2161, 2170, 2183, 2186, 2207, 2210, 2213, 2230, 2250, 2270, 2276, 2280, 2386, 2477, 2512, 2592, 2734, 2804, 2851, 2909, 3025)  # number of a future in docs/futures.html, and the years to show
BIG = ("nuke", "war", "eat_dead", "takeover", "off", "found", "failed_off", "gone", "freed", "cut", "rebel", "open")


def few_colours(picture):
    """GIFs have few colours, and the Earth would take them all. So the colours of the players keep their places."""
    pigments = [(237, 241, 245), (169, 193, 255), (255, 196, 107), (143, 224, 160), (111, 214, 255), (255, 102, 80), (154, 167, 182)]
    kept = [round(a * k + b * (1 - k)) for c in pigments for k in (1, .6) for a, b in zip(c, (4, 7, 12))]
    free = COLOURS - len(kept) // 3
    found = picture.quantize(free, dither=Image.Dither.NONE).getpalette()[:3 * free]
    palette = Image.new("P", (1, 1))
    palette.putpalette((kept + found + kept[:3] * 256)[:768])
    return picture.quantize(palette=palette, dither=Image.Dither.NONE)


def find_browser():
    browser = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
    return browser or sys.exit("Chrome or Edge was not found")


def browse(browser, folder, *more, w=W, h=H):
    return subprocess.run([browser, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--disable-background-networking",
                           f"--user-data-dir={folder / 'profile'}", f"--window-size={w},{h}", "--force-device-scale-factor=1", "--virtual-time-budget=9000", *more], capture_output=True, timeout=300, check=True)


def beats(events):
    """The same list of moments as the timelapse in the page: a day, and then what happened, for every round. Returns [(number, ms, worth)]"""
    out, k = [(0, 2600, 9)], 1
    for r in sorted({e["round"] for e in events if e["event"] == "round"}):
        here = [e for e in events if e["round"] == r]
        acts = [e for e in here if e["event"] == "act"]
        order = [n for n in ("North", "Coast", "South", "the AI") if any(a["name"] == n for a in acts)]
        day = next((a for a in acts if a["name"] == order[(r - 1) % len(order)]), None) if order else None
        if day:
            out.append((k, min(3400, 900 + 12 * len(day["life"])), 5 if (r - 1) % 4 == 0 else 2))
            k += 1
        hits = [e for e in here if e.get("text")]
        if hits:
            out.append((k, 1200 + 400 * min(3, len(hits)), 6 if any(e["event"] in BIG for e in hits) else 1))
            k += 1
    for e in events:
        if e["event"] in ("message", "over"):
            out.append((k, 3600, 9))
            k += 1
    return out


def shoot(browser, folder, addresses):
    """One picture of each address. A few are stacked in one tall page, so the browser starts less often."""
    images = []
    for i in range(0, len(addresses), PER_SHEET):
        part, png, html = addresses[i:i + PER_SHEET], folder / f"{i}.png", folder / f"{i}.html"
        html.write_text("<style>body{margin:0}iframe{display:block;border:0}</style>" + "".join(f'<iframe width={W} height={H} src="{x}"></iframe>' for x in part), encoding="utf-8")
        browse(browser, folder, f"--screenshot={png}", html.as_uri(), h=H * len(part))
        whole = Image.open(png).convert("RGB")
        images += [whole.crop((0, H * j, W, H * (j + 1))) for j in range(len(part))]
        print(f"filmed {len(images)} of {len(addresses)}", flush=True)
    return images


def save(pictures, times, name):
    frames, out = [few_colours(p.resize(SMALL, Image.LANCZOS)) for p in pictures], ROOT / "docs" / name
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=True)
    print(f"docs/{name}: {len(frames)} pictures, {sum(times) / 1000:.0f} seconds, {out.stat().st_size / 1e6:.1f} MB")


def main():
    browser = find_browser()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        if "--card" in sys.argv:
            browse(browser, Path(d), f"--screenshot={ROOT / 'docs' / 'preview.png'}", (ROOT / "docs" / "futures.html").as_uri() + "?frame=1&at=2122#future-21")
            return print("wrote docs/preview.png")
        if "--future" in sys.argv:
            page = (ROOT / "docs" / "futures.html").as_uri()
            pictures = shoot(browser, Path(d), [f"{page}?frame=1&spin={.3 - .16 * i:.2f}&at={year}#future-{FUTURE}" for i, year in enumerate(YEARS)])
            return save(pictures, [2000] * len(YEARS), "future.gif")
        games = all_games()
        if not games:
            sys.exit("There is no finished game in runs/ yet.")
        film = beats(games[0]["events"])
        while len(film) > MOST:
            low = min(w for _, _, w in film)
            weak = [x for x in film if x[2] == low]
            film.remove(weak[len(weak) // 2])
        page, spin = (ROOT / "docs" / "index.html").as_uri(), .3
        pictures = shoot(browser, Path(d), [f"{page}?frame={n}&spin={spin - .16 * i:.2f}" for i, (n, _, _) in enumerate(film)])
    pictures[len(pictures) // 2].save(ROOT / "docs" / "preview.png")
    save(pictures, [ms for _, ms, _ in film], "replay.gif")


if __name__ == "__main__":
    main()
