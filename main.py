import pygame as pg
import gps
import time
import map_handler as mh

def get_location() -> tuple[float, float]:
    while True:
        report = session.next()
        if report["class"] == "TPV":
            if hasattr(report, "lat") and hasattr(report, "lon"):
                lat = report.lat
                lon = report.lon

            print(lon, lat)
            return lat, lon

def get_screen_pos(zoom: int, lat: float, lon: float) -> tuple[int, int]:
    im_width = 512 #256
    im_height = 512 #256

    tx, ty = mh.coords_to_pos(zoom, lat, lon)
    mod_x = tx - int(tx)
    mod_y = ty - int(ty)
    print(tx, ty)

    scr_x = im_width * mod_x
    scr_y = im_height * mod_y

    return int(scr_x), int(scr_y)

scr_size = scr_width, scr_height = (512, 512)
screen = pg.display.set_mode(scr_size)
clock = pg.time.Clock()
fps = 24
running = True

session = gps.gps(mode=gps.WATCH_ENABLE)
gps_cooldown = 2
last_gps_get = 0
zoom = 18
lat, lon = None, None
point = None, None
path = None

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

    now = time.monotonic()
    if now - last_gps_get > gps_cooldown:
        lat, lon = get_location()
        last_gps_get = now
        path = mh.get_tile(zoom, lat, lon) or path
        point = get_screen_pos(zoom, lat, lon)
        print(path)


    screen.fill(0xff00ff)
    if path is not None:
        image = pg.image.load(path)
        screen.blit(pg.transform.scale2x(image), (0, 0))
        pg.draw.circle(screen, 0xff0000, point, 8)
    pg.display.flip()
    clock.tick(fps)
