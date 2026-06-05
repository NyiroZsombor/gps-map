import math
import requests
from pathlib import Path

def coords_to_pos(zoom: int, lat: float, lon: float) -> tuple[float, float]:
    scale = (1 << zoom)
    x = (lon + 180) / 360 * scale
    lat_rad = math.radians(lat)
    y = (1 - math.asinh(math.tan(lat_rad)) / math.pi) / 2 * scale

    return x, y

def get_tile(z: int, x: float, y: float) -> Path | None:
    x, y = map(int, coords_to_pos(z, x, y))
    path = Path(f"cache/{z}/{x}/{y}.png")

    if path.exists():
        return path

    path.parent.mkdir(parents=True, exist_ok=True)

    url = f"https://tile.openstreetmap.org/{z}/{x}/{y}.png"

    r = requests.get(url, headers={
        "User-Agent": "PythonGPSMap/1.0"
    })

    if r.status_code == 200:
        path.write_bytes(r.content)
        return path

    return None

if __name__ == "__main__":
    import sys
    z = int(sys.argv[1])
    x, y = map(float, sys.argv[2:4])
    print(get_tile(z, x, y))

