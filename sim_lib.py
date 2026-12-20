import math
import pygame
from pygame.math import Vector2
import random
import pygame

from config import *


class Player:
    color = COLORS[0]           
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

        if self.vel.length() < MAX_SPEED:
            self.vel += self.accel * dt
        

        self.pos.x %= W
        self.pos.y %= H

    def add_velocity(self, vec):
        self.vel += vec

    def limit_speed(self):
        if self.vel.length_squared() > MAX_SPEED * MAX_SPEED:
            self.vel.scale_to_length(MAX_SPEED)

    def check_wall(self, walls):
        for w in walls:
            if w.check_collision(self):
                self.vel = -self.vel
                self.accel = Vector2(0,0)


class Player_2(Player):
    color = COLORS[1]            
    def update(self, dt, keys):
        self.pos += self.vel * dt

        ax = (keys[pygame.K_d] - keys[pygame.K_a])
        ay = (keys[pygame.K_s] - keys[pygame.K_w])

        if (ax or ay):
            self.accel += ACCEL * Vector2(ax, ay)
        elif self.vel != 0:
            self.accel = -SLOW * self.vel

        if self.vel.length() < MAX_SPEED:
            self.vel += self.accel * dt
        
        self.pos.x %= W
        self.pos.y %= H


class Follower(Player):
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


class Puller(Player):
    color = PULLER_COLOR        
    def __init__(self, pos, vel, strength):
        super().__init__(pos, vel)
        self.vel = Vector2(0, 0)     
        self.strength = strength

    def update(self, dt, keys):
    
        for m in players:
            d = self.pos - m.pos     
            if d.length_squared() == 0:
                continue              
            r2 = max(d.length_squared(), MIN_PULL_R2) 
            m.add_velocity(d.normalize() * (self.strength / r2) * dt)


        self.pos.x %= W
        self.pos.y %= H


class Pusher(Player):
    color = PUSHER_COLOR         
    def __init__(self, pos, vel, strength):
        super().__init__(pos, vel)
        self.vel = Vector2(0,0)
        self.strength = strength

    def update(self, dt, keys):

        for m in players:
                    d = self.pos - m.pos     
                    if d.length_squared() == 0:
                        continue              
                    r2 = max(d.length_squared(), MIN_PULL_R2) 
                    m.add_velocity(d.normalize() * (self.strength / r2) * dt * -1)        

        self.pos.x %= W
        self.pos.y %= H


class wall:
    color = WALL_COLOR

    def __init__(self, pos, size):
        self.pos = Vector2(pos)
        self.size = size

    def check_collision(self, player):
        hw, hh = self.size[0] / 2, self.size[1] / 2
        cx = max(self.pos.x - hw, min(player.pos.x, self.pos.x + hw))
        cy = max(self.pos.y - hh, min(player.pos.y, self.pos.y + hh))
        return (player.pos - Vector2(cx, cy)).length_squared() <= 8 ** 2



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

def check_kill(players):
    if players[0].pos.distance_to(players[1].pos) >= KILL_DIST:
        return None
    s = [m.vel.length() for m in players]
    if s[0] > s[1] :
        return 0
    if s[1] > s[0] :
        return 1
    return None

def spawn_player_1():
    p1 = Player(SPAWNS[0], (0, 0)) 
    players.append(p1)

def spawn_player_2():
    p2 = Player_2(SPAWNS[1], (0, 0))    
    players.append(p2)

def spawn_pullers(puller_count):
    pullers = [Puller((random.uniform(0, W), random.uniform(0, H)),
                      (0, 0), PULL_STRENGTH) for _ in range(puller_count)]
    objects.extend(pullers)

def spawn_pushers(pusher_count):
    pushers = [Pusher((random.uniform(0, W), random.uniform(0, H)),
                  (0, 0), PUSH_STRENGTH) for _ in range(pusher_count)]
    objects.extend(pushers)

def spawn_wall(position, size):
    walls.append(wall(position, size))
