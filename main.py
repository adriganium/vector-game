from sim_lib import *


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

    spawn_player_1()
    spawn_player_2()


    pusher_count = random.randint(0, 2)
    puller_count = random.randint(0, 2)
    spawn_pullers(puller_count)
    spawn_pushers(pusher_count)

    spawn_wall(Vector2(random.uniform(0, W), random.uniform(0, H)), WALL_SIZE)

    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        dt = min(dt, 1 / 20)

        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                running = False

        keys = pygame.key.get_pressed()

        for group in (players, objects):
            for m in group:
                if m.update(dt, keys):
                    running = False
                m.limit_speed()
                m.check_wall(walls)


        killer = check_kill(players)
        if killer is not None:
            scores[killer] += 1
            for m, (x, y) in zip(players, SPAWNS):
                respawn(m, x, y)
            objects.clear()
            pusher_count = random.randint(0, 3)
            puller_count = random.randint(0, 3)
            spawn_pullers(puller_count)
            spawn_pushers(pusher_count)
            spawn_wall(Vector2(random.uniform(0, W), random.uniform(0, H)), WALL_SIZE)


            
            

        screen.fill(BG)
    
        for group in (players, objects):
            for m in group:
                pygame.draw.circle(screen, m.color, m.pos, 8)
                draw_arrow(screen, m.pos, m.vel, VEC_SCALE, PUSHER_COLOR)
                draw_arrow(screen, m.pos, m.accel, VEC_SCALE, PULLER_COLOR, width=2)

        for w in walls:
            r = pygame.Rect((0, 0), w.size)   
            r.center = w.pos                  
            pygame.draw.rect(screen, WALL_COLOR, r)


        v = players[0].vel
        hud = font.render(f"speed {v.length():6.1f} px/s   "
                          f"vx {v.x:+6.1f}  vy {v.y:+6.1f}",
                          True, (220, 220, 220))
        score_hud = font.render(f"P1 {scores[0]} {scores[1]} P2",
                                True, (220, 220, 220))

        screen.blit(hud, (12, 10))
        screen.blit(score_hud, (12, 38))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
