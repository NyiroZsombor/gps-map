from math import ceil
import pygame as pg
import gpsd
import time
import map_handler as mh

class TileMap:
    im_width = 256
    im_height = 256

    def __init__(self, scr_width: int, scr_height: int):
        self.tile_width = ceil(scr_width / self.im_width) + 1
        self.tile_height = ceil(scr_height / self.im_height) + 1
        tile_width = self.tile_width
        tile_height = self.tile_height
        print(f"{tile_width=}, {tile_height=}")


    def update_paths(self, z: int, lat: float, lon: float):
        x, y = map(lambda x: int(x), mh.coords_to_pos(z, lat, lon))
        self.paths = []

        for i in range(self.tile_width * self.tile_width):
            dx = i % self.tile_width - self.tile_width // 2
            dy = i // self.tile_width - self.tile_height // 2
            self.paths.append(mh.get_tile(z, x + dx, y + dy))
            # print(self.paths[-1])


    def get_topleft(self, point: tuple[int, int]) -> tuple[int, int]:
        return (
            # -point[0] + scr_width // 2 - im_width,
            # -point[1] + scr_height // 2 - im_height
            -int(point[0]) - self.tile_width // 2 + round(point[0] % 1),
            -int(point[1]) - self.tile_height // 2 + round(point[1] % 1)
        )


    def render(self, surf: pg.Surface, point: tuple[int, int]):
        topleft = self.get_topleft(point)

        for i in range(len(self.paths)):
            x = i % self.tile_width
            y = i // self.tile_width
            image = pg.image.load(self.paths[i])
            surf.blit(image, (
                int(x * self.im_width) + topleft[0],
                int(y * self.im_height) + topleft[1]
            ))


def get_location() -> tuple[float, float]:
    packet = gpsd.get_current()
    return packet.lon, packet.lat

def get_screen_pos(zoom: int, lat: float, lon: float) -> tuple[int, int]:
    tx, ty = mh.coords_to_pos(zoom, lat, lon)
    mod_x = tx - int(tx)
    mod_y = ty - int(ty)
    # print(tx, ty)

    scr_x = TileMap.im_width * mod_x
    scr_y = TileMap.im_height * mod_y

    return int(scr_x), int(scr_y)

pg.mouse.set_visible(False)
screen = pg.display.set_mode((0, 0), pg.FULLSCREEN)
scr_size = scr_width, scr_height = screen.get_size()
clock = pg.time.Clock()
fps = 24
running = True

session = None
try:
    session = gpsd.connect()
except UserWarning:
    print("unable to connect to gps")

gps_cooldown = 2
last_gps_get = 0

zoom = 18
lat, lon = 47.1887, 18.4143
tile_map = TileMap(*scr_size)
tile_map.update_paths(zoom, lat, lon)

point = get_screen_pos(zoom, lat, lon)
speed = 180 / 2**zoom / 4
dx, dy = 0, 0

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False
        elif event.type == pg.KEYDOWN:
            if session is None:
                if event.key == pg.K_RIGHT:
                    lon += speed
                if event.key == pg.K_LEFT:
                    lon -= speed
                if event.key == pg.K_UP:
                    lat += speed
                if event.key == pg.K_DOWN:
                    lat -= speed
                tile_map.update_paths(zoom, lat, lon)
                point = get_screen_pos(zoom, lat, lon)


    now = time.monotonic()
    if now - last_gps_get > gps_cooldown and session is not None:
        if session is not None:
            lat, lon = get_location()

        last_gps_get = now
        tile_map.update_paths(zoom, lat, lon)
        point = get_screen_pos(zoom, lat, lon)
        # print(paths[0])

    screen.fill(0xff00ff)
    tile_map.render(screen, point)

    pg.draw.circle(screen, 0xff0000, (
        scr_width // 2,
        scr_height // 2
    ), 8)
    pg.display.flip()
    clock.tick(fps)

