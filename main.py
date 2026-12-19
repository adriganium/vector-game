from sim_lib import *


def check_kill(players):
    if players[0].pos.distance_to(players[1].pos) >= KILL_DIST:
        return None
    s = [m.vel.length() for m in players]
    if s[0] > s[1] :
        return 0
    if s[1] > s[0] :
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


    p1 = Player_2(SPAWNS[0], (0, 0))          
    p2 = Player(SPAWNS[1], (0, 0))              
    well = Puller((random.uniform(0, W), random.uniform(0, H)),
                  (0, 0), PULL_STRENGTH)
    well1 = Puller((random.uniform(0, W), random.uniform(0, H)),
                  (0, 0), PULL_STRENGTH)
    well2 = Puller((random.uniform(0, W), random.uniform(0, H)),
                  (0, 0), PULL_STRENGTH)



    players[:] = [p1, p2,] 
    objects[:] = [well, well1, well2]

   #          Follower((p1.pos.x, 60), (0, 0), p1),     # one follower each,
   #           Follower((p2.pos.x, H - 60), (0, 0), p2)] # spawned away from its target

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


        killer = check_kill(players)
        if killer is not None:
            scores[killer] += 1
            for m, (x, y) in zip(players, SPAWNS):
                respawn(m, x, y)
            for w in (well, well1, well2):
                respawn(w, random.uniform(0, W), random.uniform(0, H))
            
            

        screen.fill(BG)
    
        for group in (players, objects):
            for i, m in enumerate(group):
                pygame.draw.circle(screen, COLORS[i], m.pos, 8)
                draw_arrow(screen, m.pos, m.vel, VEC_SCALE, (235, 70, 70))
                draw_arrow(screen, m.pos, m.accel, VEC_SCALE, (80, 220, 120), width=2)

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
