"""Build the public Pages site from the versioned client bundle."""
import re
import shutil
import struct
from pathlib import Path
from zipfile import ZipFile

out = Path("dist")
out.mkdir(exist_ok=False)
url = "https://mattya189.github.io/vigna/"
description = "赤い屋根の広場から、車で青峰学園へ。ブドウ畑と街が広がる9 km²の丘を自由に歩ける3Dブラウザゲーム。スマホは横向きで遊べます。"
with ZipFile("vigna-release.zip") as package:
    for item in package.infolist():
        name = item.filename
        if item.is_dir():
            continue
        if not re.fullmatch(r'(index\.html|(?:MESHOPT|THREE)-LICENSE\.txt|assets/[a-zA-Z0-9_.-]+\.(?:js|css)|art/v[0-9]+/[a-zA-Z0-9_.-]+\.glb)', name):
            raise ValueError(f"Unexpected distribution path {name}")
        file = out / name
        file.parent.mkdir(parents=True, exist_ok=True)
        data = package.read(item)
        if not data:
            raise ValueError(f"Empty file {name}")
        if file.suffix == ".glb" and struct.unpack("<4sII", data[:12]) != (b"glTF",2,len(data)):
            raise ValueError(f"Invalid GLB {name}")
        file.write_bytes(data)
index = out / "index.html"
html = index.read_text(encoding="utf-8")
required = ["THREE-LICENSE.txt", "MESHOPT-LICENSE.txt"]
required += [f"art/v1/vendemmia-{i}.glb" for i in range(3)]
required += re.findall(r'(?:href|src)="\./(assets/[^"]+)"', html)
for name in required:
    if not (out / name).is_file():
        raise FileNotFoundError(name)
for pattern in ("index-*.js","index-*.css","terrain.worker-*.js","three-*.js","GLTFLoader-*.js","meshopt_decoder.module-*.js"):
    if not any((out / "assets").glob(pattern)):
        raise FileNotFoundError(pattern)
shutil.copyfile("plaza.jpg", out / "plaza.jpg")
metadata = f"""
<link rel="canonical" href="{url}">
<meta name="description" content="{description}">
<meta property="og:locale" content="ja_JP">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="VIGNA ｜ 葡萄の丘">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{url}plaza.jpg">
<meta property="og:image:alt" content="中央広場の噴水と時計塔、赤いクーペ">
<meta name="twitter:card" content="summary_large_image">
"""
index.write_text(html.replace("</head>",metadata+"</head>"),encoding="utf-8")
print(f"Built {url} with {sum(p.is_file() for p in out.rglob('*'))} files")
