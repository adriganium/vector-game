import math
import pygame
from pygame.math import Vector2

W, H = 900, 600
FPS = 60
BG = (18, 20, 26)
VEC_SCALE = 15   
ACCEL = 2
SLOW = 1
FOLLOWER_SPEED = 100
QUIT_DIST = 20         
MIN_PULL_R2 = 50 * 50  # pullers pull as if the closest distance were 50 px


class Mover:
    def __init__(self, pos, vel):
        self.pos = Vector2(pos)   
        self.vel = Vector2(vel)   
        self.accel = Vector2()

    def update(self, dt, keys):

        self.pos += self.vel * dt

        ax = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
        ay = (keys[pygame.K_DOWN]  - keys[pygame.K_UP])

        if (ax or ay) :
            self.accel += ACCEL * Vector2(ax, ay)
        elif self.vel != 0 :
            self.accel = -SLOW * self.vel

        self.vel += self.accel * dt

        self.pos.x %= W
        self.pos.y %= H

    def add_velocity(self, vec):
        self.vel += vec


class WASDMover(Mover):
    # Same physics as Mover, but driven by W/A/S/D instead of the
    # arrow keys. Mover.update can't be reused with super() because
    # its key indexes are hardcoded, so the block is copied here.

    def update(self, dt, keys):
        self.pos += self.vel * dt

        ax = (keys[pygame.K_d] - keys[pygame.K_a])
        ay = (keys[pygame.K_s] - keys[pygame.K_w])

        if (ax or ay):
            self.accel += ACCEL * Vector2(ax, ay)
        elif self.vel != 0:
            self.accel = -SLOW * self.vel

        self.vel += self.accel * dt

        self.pos.x %= W
        self.pos.y %= H


class Follower(Mover):
                 

    def __init__(self, pos, vel, target):
        super().__init__(pos, vel)      
        self.target = target           

    def update(self, dt, keys):        
        self.pos += self.vel * dt

        desired = Vector2(self.target.pos) - self.pos

        if desired.length() < QUIT_DIST:
            return True                
            
        self.accel = desired.normalize() * FOLLOWER_SPEED - self.vel
            

        self.vel += self.accel * dt
        self.pos.x %= W
        self.pos.y %= H


class Puller(Mover):
    def __init__(self, pos, vel, strength, targets):
        super().__init__(pos, vel)
        self.vel = Vector2(0, 0)      # the well itself stays put
        self.strength = strength
        self.targets = targets        # who feels the pull (exclude self: d=0 has no direction)

    def update(self, dt, keys):
    
        for m in self.targets:
            d = self.pos - m.pos      # from the mover toward the well
            if d.length_squared() == 0:
                continue              # exact overlap: Vector2 == 0 is False, so check length
            r2 = max(d.length_squared(), MIN_PULL_R2)  # clamp = finite pull at the center
            m.add_velocity(d.normalize() * (self.strength / r2) * dt)

        self.pos += self.vel * dt
        self.vel += self.accel * dt
        self.pos.x %= W
        self.pos.y %= H




def draw_arrow(surf, origin, vec, scale, color, width=3):
    length = vec.length()
    if length < 1:
        return
    end = origin + vec.normalize() * (scale * math.log2(1 + length))
    pygame.draw.line(surf, color, origin, end, width)
    d = vec.normalize()
    head = 11
    pygame.draw.polygon(surf, color, [
        end + d * 4,
        end - d * head + Vector2(d.y, -d.x) * (head * 0.55),
        end - d * head + Vector2(-d.y, d.x) * (head * 0.55),
    ])
