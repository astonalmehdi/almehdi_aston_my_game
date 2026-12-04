import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *
from os import path
from math import degrees, atan

vec = pg.math.Vector2

def collide_hit_rect(one, two):
    # Checks if two objects are colliding
    return one.hit_rect.colliderect(two.rect)

def collide_with_walls(sprite, group, dir):
    # Checks if the object is colliding with walls
    hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
    if dir == "x":
        if hits:
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width/2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width/2
            
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    if dir == "y":
        if hits:
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height/2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height/2
        
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        # Necesary attributes needed for player
        self.game = game
        # self.coins = coins
        self.score = 0
        # Gives us coin sound
        # coin_snd = path.join(self.game.snd_dir, "coin.wav")
        # self.coin_pickup = pg.mixer.Sound(coin_snd)
        # this provides us with raster images for use in animation or otherwise
        self.image = pg.image.load(path.join(self.game.img_dir, "Character.png"))
        self.image = pg.transform.scale(self.image, (self.image.width*0.2, self.image.width*0.3))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        # player motion attributes
        self.vel = vec(0, 0)
        self.pos = vec(x, y)
        self.player_fric = -1
        self.hit_rect = PLAYER_HIT_RECT.copy()
        self.hit_rect.center = self.pos
        # dash stuff
        self.can_dash = True
        self.is_dashing = False
        self.last_dash = 0
        self.dash_duration = 200
        self.dash_cooldown = 1250
        # animation stuff
        self.current_frame = 0
        self.last_update = 0
        # shooting stuff
        self.can_shoot = True
        self.shoot_cooldown = 1250
        self.last_shot = 0
        # accounting for the states of the player
        self.jumping = False # Haven't added jump yet
        self.moving = False
        self.kills = 0

    def get_keys(self):
        self.vel = vec(0, 0)
        # Checks if any keys are being pressed to move the player
        keys = pg.key.get_pressed()
        if keys[pg.K_a]:
            self.vel.x -= PLAYER_SPEED
        if keys[pg.K_d]:
            self.vel.x += PLAYER_SPEED
        if keys[pg.K_w]:
            self.vel.y -= PLAYER_SPEED
        if keys[pg.K_s]:
            self.vel.y += PLAYER_SPEED
        if keys[pg.K_LSHIFT] and self.can_dash:
            print('dash')
            self.can_dash = False
            self.is_dashing = True
            self.last_dash = pg.time.get_ticks()
        

    def jump(self):
        pass

    def load_images(self):
        # Loads sprites for player
        # self.idle_frames = [pg.image.load(path.join(self.game.img_dir, "tarun venkat.jpg"))]
        # self.moving_frames = [pg.image.load(path.join(self.game.img_dir, "tarun venkat.jpg"))]
        pass

    def animate(self):
        # If their are multiple sprites then it will go through them
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                # self.image.set_colorkey(BLACK)
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                self.image.set_colorkey(BLACK)

    def check_coins(self):
        # Sees if the player collided with coins
        hits = pg.sprite.spritecollide(self, self.coins, True)
        self.score += len(hits)
        if hits:
            # Plays coin pickup sound and creates particles
            self.coin_pickup.play()

    def update(self):
        # self.animate()
        self.get_keys()

        if self.is_dashing:
            if pg.time.get_ticks() - self.last_dash < self.dash_duration:
                print(self.vel)
                self.vel *= 3
                print(self.vel)
                print()
            else:
                self.is_dashing = False

        if not self.can_dash:
            if pg.time.get_ticks() - self.last_dash > self.dash_cooldown:
                self.can_dash = True

        if not self.can_shoot:
            if pg.time.get_ticks() - self.last_shot  > self.shoot_cooldown:
                self.can_shoot = True

        if self.kills % 5 == 0:
            self.shoot_cooldown = 1250 - (self.kills//5) * 20
        
        self.pos += self.vel * self.game.dt
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        self.image.set_colorkey(BLACK)
        # self.check_coins()
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.collision_sprites, "x")
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.collision_sprites, "y")
        self.rect.center = self.hit_rect.center

# copied player class
class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_zombies
        Sprite.__init__(self, self.groups)
        self.game = game
        # this provides us with raster images for use in animation or otherwise
        self.image = self.image = pg.image.load(path.join(self.game.img_dir, "zombie.webp"))
        self.image = pg.transform.scale(self.image, (self.image.width*0.05, self.image.width*0.05))
        self.image.set_colorkey(WHITE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        # Movement stuff
        self.speed = 25
        self.vel = vec(0, 0)
        self.pos = vec(x, y)
        self.hit_rect = self.rect.copy()
        # animation stuff
        self.current_frame = 0
        self.last_update = 0
        # accounting for the states of the player
        self.jumping = False
        self.moving = False
        self.health = 3

    def jump(self):
        pass

    def follow(self, obj):
        # figures out what direction they need to go to follow the player
        direction = vec(obj.rect.centerx - self.rect.centerx, obj.rect.centery - self.rect.centery)
        if direction.length() > 0:
            direction = direction.normalize()
        self.vel = direction

    def load_images(self):
        # Loads the sprites for the mob
        # self.idle_frames = [self.spritesheet.get_image(64,0, TILESIZE,TILESIZE), self.spritesheet.get_image(96,0, TILESIZE,TILESIZE)]
        # self.moving_frames = [self.spritesheet.get_image(64,0, TILESIZE,TILESIZE), self.spritesheet.get_image(96,0, TILESIZE,TILESIZE)]
        pass

    def animate(self):
        # If their are multiple sprites then it will go through them
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                self.image.set_colorkey(BLACK)
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                self.image.set_colorkey(BLACK)

    def check_hits(self):
        hits = pg.sprite.spritecollide(self, self.game.all_arrows, True)
        if hits:
            self.health -= 1

    def update(self):
        # self.animate()
        if self.health == 0:
            self.game.player.kills += 1
            self.kill()

        if abs(self.pos.x - self.game.player.pos.x) <= 200 and abs(self.pos.y - self.game.player.pos.y) <= 200:
            self.follow(self.game.player)
        else:
            self.vel = vec(0, 0)
        
        self.check_hits()
        self.image.set_colorkey(WHITE)
        self.pos += self.vel * self.speed * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.collision_sprites, "x")
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.collision_sprites, "y")
        self.rect.center = self.hit_rect.center

# copied mob class
class Boss(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = self.image = pg.image.load(path.join(self.game.img_dir, "boss.webp"))
        self.image.set_colorkey(WHITE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        # Movement stuff
        self.speed = 75
        self.vel = vec(0, 0)
        self.pos = vec(x, y)
        self.hit_rect = self.rect.copy()
        # animation stuff
        self.current_frame = 0
        self.last_update = 0
        # accounting for the states of the player
        self.jumping = False
        self.moving = False
        self.health = 50
        self.directions =[]

    def follow(self, obj):
        # figures out what direction they need to go to follow the player
        direction = vec(obj.rect.centerx - self.rect.centerx, obj.rect.centery - self.rect.centery)
        if direction.length() > 0:
            direction = direction.normalize()
        self.vel = direction
    
    def check_hits(self):
        hits = pg.sprite.spritecollide(self, self.game.all_arrows, True)
        if hits:
            self.health -= 1

    def bomb(self):
        for direction in self.directions:
            Arrow(self.game, vec(self.pos.x, self.pos.y), direction)

    def update(self):
        # self.animate()
        if self.health == 0:
            self.game.player.kills += 1
            self.kill()

        if abs(self.pos.x - self.game.player.pos.x) <= 400 and abs(self.pos.y - self.game.player.pos.y) <= 400:
            self.follow(self.game.player)
        else:
            self.vel = vec(0, 0)
        
        self.check_hits()
        self.pos += self.vel * self.speed * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.collision_sprites, "x")
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.collision_sprites, "y")
        self.rect.center = self.hit_rect.center

# Copied from wall
class Arrow(Sprite):
    def __init__(self, game, pos, direction):
        # Creates arrow attributes
        self.groups = game.all_sprites, game.all_arrows
        Sprite.__init__(self, self.groups)
        self.game = game
        # Changes the size and orientation of the arrow depending on the direction
        self.image = pg.image.load(path.join(self.game.img_dir, "arrow.png"))
        self.image = pg.transform.scale(self.image, (self.image.width * 0.02, self.image.height * 0.02))
        self.image = pg.transform.rotate(self.image, -degrees(atan(direction.y/direction.x)))
        self.image = pg.transform.flip(self.image, True if direction.x < 0 else False, True if direction.x < 0 else False)
        self.rect = self.image.get_rect()
        self.vel = direction * 10
        self.pos = pos
        self.rect.center = self.pos
        # Sets a countdown so that the particles can disappear after a little
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)

    def update(self):
        # Countsdown till a certain time
        self.countdown.ticking()
        # Moving particle
        self.pos += self.vel
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        if self.countdown.delta > 1.2:
            self.kill()

class Tile(Sprite):
    def __init__(self, pos, surf, groups):
        Sprite.__init__(self, groups)
        self.image = surf
        self.rect = self.image.get_rect(center = pos)

# Copied from wall class
class Surface(Sprite):
    def __init__(self, game, x, y, color):
        self.groups = game.all_sprites, game.all_tiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.vx, self.vy = 0, 0
        self.x = x * TILESIZE
        self.y = y * TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

# Copied from wall class
class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        pg.draw.circle(self.image, YELLOW, (TILESIZE/2, TILESIZE/2), TILESIZE/2)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.vx, self.vy = 0, 0
        self.x = x * TILESIZE
        self.y = y * TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y