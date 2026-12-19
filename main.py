import random

import pygame
from pygame.math import Vector2

from sim_lib import W, H, BG, FPS, VEC_SCALE, Mover, WASDMover, Follower, Puller, draw_arrow

KILL_DIST = 16        # centers closer than this = contact
MIN_KILL_SPEED = 30   # the winner has to actually be moving
PULL_STRENGTH = 3_000_000   # pull accel = strength / r^2  (at r=300px: 33 px/s^2)
SPAWNS = ((W * 0.25, H / 2), (W * 0.75, H / 2))
COLORS = [(120, 170, 255), (255, 170, 90),      # players
          (80, 110, 180), (180, 110, 80),       # their followers (dimmer)
          (190, 110, 255), (150, 90, 230), (225, 150, 255)]   # three wells


def check_kill(movers):
    """On contact, the clearly faster mover kills the slower one.
    Returns the winner's index, or None if nothing happened."""
    if movers[0].pos.distance_to(movers[1].pos) >= KILL_DIST:
        return None
    s = [m.vel.length() for m in movers]
    if s[0] > s[1] and s[0] > MIN_KILL_SPEED:
        return 0
    if s[1] > s[0] and s[1] > MIN_KILL_SPEED:
        return 1
    return None


def respawn(m, x, y):
    m.pos = Vector2(x, y)
    m.vel = Vector2(0, 0)
    m.accel = Vector2(0, 0)


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("live-vector")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 26)

    p1 = WASDMover(SPAWNS[0], (0, 0))           # P1: WASD
    p2 = Mover(SPAWNS[1], (0, 0))               # P2: arrow keys (original class)
    well = Puller((random.uniform(0, W), random.uniform(0, H)),
                  (0, 0), PULL_STRENGTH, [p1, p2])
    well1 = Puller((random.uniform(0, W), random.uniform(0, H)),
                  (0, 0), PULL_STRENGTH, [p1, p2])
    well2 = Puller((random.uniform(0, W), random.uniform(0, H)),
                  (0, 0), PULL_STRENGTH, [p1, p2])



    movers = [p1, p2, well, well1, well2]   # no followers spawned
   #          Follower((p1.pos.x, 60), (0, 0), p1),     # one follower each,
   #           Follower((p2.pos.x, H - 60), (0, 0), p2)] # spawned away from its target
    scores = [0, 0]
    msg = "ram the slower mover - mind the violet wells"

    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        dt = min(dt, 1 / 20)

        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                running = False

        keys = pygame.key.get_pressed()
        for m in movers:
            if m.update(dt, keys):
                running = False

        killer = check_kill(movers)
        if killer is not None:
            scores[killer] += 1
            msg = f"P{killer + 1} killed P{2 - killer}"
            for m, (x, y) in zip(movers, SPAWNS):
                respawn(m, x, y)
            for w in (well, well1, well2):
                respawn(w, random.uniform(0, W), random.uniform(0, H))
            
            

        screen.fill(BG)
        for i, m in enumerate(movers):
            pygame.draw.circle(screen, COLORS[i], m.pos, 8)
            draw_arrow(screen, m.pos, m.vel, VEC_SCALE, (235, 70, 70))
            draw_arrow(screen, m.pos, m.accel, VEC_SCALE, (80, 220, 120), width=2)

        v = movers[0].vel
        hud = font.render(f"speed {v.length():6.1f} px/s   "
                          f"vx {v.x:+6.1f}  vy {v.y:+6.1f}",
                          True, (220, 220, 220))
        score_hud = font.render(f"P1 {scores[0]}   {msg}   {scores[1]} P2",
                                True, (220, 220, 220))

        screen.blit(hud, (12, 10))
        screen.blit(score_hud, (12, 38))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
