from pathlib import Path
import base64

def read(name):
    return Path(name).read_text()

html = read("index.html")
font = base64.b64encode(Path("assets/game.woff2").read_bytes()).decode()
css = read("style.css").replace("assets/game.woff2", "data:font/woff2;base64," + font)
html = html.replace('<link rel="stylesheet" href="style.css">', "<style>" + css + "</style>")
for script in ["assets/matter.min.js", "art.js", "game.js"]:
    html = html.replace(f'<script src="{script}"></script>', "<script>" + read(script) + "</script>")
for license_file in ["assets/Matter-LICENSE", "assets/Noto-LICENSE"]:
    html += "\n<!--\n" + read(license_file) + "\n-->"
Path("軽トラ限界引っ越し.html").write_text(html)
