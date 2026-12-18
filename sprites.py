import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *
from os import path
from math import degrees, atan2, radians, sin, cos
from random import uniform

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
        self.kills = 0
        # Taking damage
        self.vulnerable = True
        self.vulnerability = 300
        self.last_hit = 0
        self.health = 20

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
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def check_coins(self):
        # Sees if the player collided with coins
        hits = pg.sprite.spritecollide(self, self.coins, True)
        self.score += len(hits)
        if hits:
            # Plays coin pickup sound and creates particles
            self.coin_pickup.play()

    def check_hits(self):
        # Checks whether the player should take damage from anything

        hits = pg.sprite.spritecollide(self, self.game.all_zombies, False)
        if hits:
            self.health -= len(hits)
            self.last_hit = pg.time.get_ticks()
            self.vulnerable = False
        
        hits = pg.sprite.spritecollide(self, self.game.all_missiles, True)
        if hits:
            self.health -= len(hits)
            self.last_hit = pg.time.get_ticks()
            self.vulnerable = False

    def update(self):
        # If the player runs out of health then it sets game.lost to True which causes the lose screen to appear

        if self.health <= 0:
            self.game.lost = True

        # Checks for damage
        if self.vulnerable:
            self.check_hits()
        
        self.get_keys()

        # If the player is dashing than it will triple its veloctiy
        if self.is_dashing:
            if pg.time.get_ticks() - self.last_dash < self.dash_duration:
                self.vel *= 3
            else:
                self.is_dashing = False

        # Checks whether the cooldown for certain actions are over
        if not self.can_dash:
            if pg.time.get_ticks() - self.last_dash > self.dash_cooldown:
                self.can_dash = True

        if not self.can_shoot:
            if pg.time.get_ticks() - self.last_shot  > self.shoot_cooldown:
                self.can_shoot = True

        if not self.vulnerable:
            if pg.time.get_ticks() - self.last_hit  > self.vulnerability:
                self.vulnerable = True

        # Decreases cooldown for shooting the more kills you have
        if self.kills % 5 == 0:
            self.shoot_cooldown = 1250 - (self.kills//5) * 20

        # Updates position
        self.pos += self.vel * self.game.dt
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        self.image.set_colorkey(PLAYER_BLACK)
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
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        # Movement stuff
        self.speed = 35
        self.vel = vec(0, 0)
        self.pos = vec(x, y)
        self.hit_rect = self.rect.copy()
        # animation stuff
        self.current_frame = 0
        self.last_update = 0
        # Taking damage
        self.vulnerable = True
        self.vulnerability = 300
        self.last_hit = 0
        self.health = 3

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
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def check_hits(self):
        # Checks whether it gets hit from arrows or sword
        hits = pg.sprite.spritecollide(self, self.game.all_arrows, True)
        if hits:
            self.health -= len(hits)
            self.vulnerable = False
            self.last_hit = pg.time.get_ticks()
        
        if pg.sprite.collide_rect(self.game.sword, self):
            self.health -= 1
            self.vulnerable = False
            self.last_hit = pg.time.get_ticks()

    def update(self):
        # Checks for damage
        if self.vulnerable:
            self.check_hits()

        # The enemy becomes immune after taking damage for a little and resets it here
        if not self.vulnerable:
            if pg.time.get_ticks() - self.last_hit  > self.vulnerability:
                self.vulnerable = True

        # Increases player kill count
        if self.health <= 0:
            self.game.player.kills += 1
            self.kill()

        # Checks whether the player is close to the mob and if so then it will follow the player
        if abs(self.pos.x - self.game.player.pos.x) <= 300 and abs(self.pos.y - self.game.player.pos.y) <= 300:
            self.follow(self.game.player)
        else:
            self.vel = vec(0, 0)

        # Updates position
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
        self.image = self.image = pg.image.load(path.join(self.game.img_dir, "boss.png"))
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
        self.health = 50
        # Missile Stuff
        self.last_missile = 0
        self.missile_cooldown = 3000
        # Taking damage
        self.vulnerable = True
        self.vulnerability = 300
        self.last_hit = 0

    def follow(self, obj):
        # figures out what direction they need to go to follow the player
        direction = vec(obj.rect.centerx - self.rect.centerx, obj.rect.centery - self.rect.centery)
        if direction.length() > 0:
            direction = direction.normalize()
        self.vel = direction
    
    def check_hits(self):
        # Checks whether it gets hit from arrows or sword
        hits = pg.sprite.spritecollide(self, self.game.all_arrows, True)
        if hits:
            self.health -= len(hits)
            self.vulnerable = False
            self.last_hit = pg.time.get_ticks()
        
        if pg.sprite.collide_rect(self.game.sword, self):
            self.health -= 1
            self.vulnerable = False
            self.last_hit = pg.time.get_ticks()

    def update(self):
        # Checks for damage
        if self.vulnerable:
            self.check_hits()

        # The enemy becomes immune after taking damage for a little and resets it here
        if not self.vulnerable:
            if pg.time.get_ticks() - self.last_hit  > self.vulnerability:
                self.vulnerable = True

        # Increases player kill count
        if self.health <= 0:
            self.game.won = True
            self.game.player.kills += 1
            self.kill()

        # Makes the boss shoot missiles every now and then
        if pg.time.get_ticks() - self.last_missile >= self.missile_cooldown:
            Missile(self.game, self.rect.center)
            self.last_missile = pg.time.get_ticks()

        # Checks whether the player is close to the boss and if so then it will follow the player        
        if abs(self.pos.x - self.game.player.pos.x) <= 400 and abs(self.pos.y - self.game.player.pos.y) <= 400:
            self.follow(self.game.player)
        else:
            self.vel = vec(0, 0)

        # Updates position
        self.image.set_colorkey(BLACK)
        self.pos += self.vel * self.speed * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.collision_sprites, "x")
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.collision_sprites, "y")
        self.rect.center = self.hit_rect.center

# Copied from particle
class Arrow(Sprite):
    def __init__(self, game, pos, direction, angle):
        # Creates arrow attributes
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        # Changes the size and orientation of the arrow depending on the direction
        if angle != 0:
            direction = self.rotate_arrow(direction, angle).normalize()
        
        self.image = pg.image.load(path.join(self.game.img_dir, "arrow.png"))
        self.image = pg.transform.scale(self.image, (self.image.width * 0.02, self.image.height * 0.02))
        self.image = pg.transform.rotate(self.image, -degrees(atan2(direction.y, direction.x)))
        self.rect = self.image.get_rect()
        self.vel = direction * 10
        self.pos = pos
        self.rect.center = self.pos
        # Sets a countdown so that the particles can disappear after a little
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)

    def rotate_arrow(self, direction, angle):
        # Prompted Chatgpt on how to figure out the right angle to turn the arrow
        rad = radians(angle)
        cos_a, sin_a = cos(rad), sin(rad)
        return vec(direction.x * cos_a - direction.y * sin_a, direction.x * sin_a + direction.y * cos_a)

    def update(self):
        # Countsdown till a certain time
        self.countdown.ticking()
        # Moving particle
        self.pos += self.vel
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        # Kills arrow if it doesn't hit anything for a little
        if self.countdown.delta > 0.8:
            self.kill()

# Copied from arrow
class Missile(Sprite):
    def __init__(self, game, pos):
        # Creates missile attributes
        self.groups = game.all_sprites, game.all_missiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.original_image = pg.image.load(path.join(self.game.img_dir, "missile.png"))
        self.image = self.original_image
        self.rect = self.image.get_rect()
        self.vel = vec(0, 0)
        self.pos = vec(pos)
        self.rect.center = self.pos
        # Sets a countdown so that the particles can disappear after a little
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)

    def follow(self):
        # figures out what direction they need to go to follow the player
        direction = vec(self.game.player.rect.centerx - self.rect.centerx, self.game.player.rect.centery - self.rect.centery)
        if direction.length() > 0:
            direction = direction.normalize()
        self.vel = direction

    def update(self):
        # Countsdown till a certain time
        self.countdown.ticking()
        self.image.set_colorkey(BLACK)
        self.follow()
        # Rotates the missile towards wherever the player is cuz its a homing missile
        self.image = pg.transform.rotate(self.original_image, -degrees(atan2(self.vel.y, self.vel.x)))
        self.pos += self.vel * 7
        self.rect.center = self.pos
        if self.countdown.delta > 10:
            self.kill()

class Sword(Sprite):
    def __init__(self, game):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        # sword stuff
        self.can_slice = True
        self.slicing = False
        self.slice_cooldown = 1250
        self.last_slice = 0
        self.hide = True

        self.angle = 0
        self.spin_speed = 360
        self.radius = 30

        self.original_image = pg.image.load(path.join(self.game.img_dir, "sword.png"))
        self.original_image = pg.transform.scale(self.original_image,(int(self.original_image.width * 0.03),int(self.original_image.height * 0.03)))

        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()

    def update(self):
        now = pg.time.get_ticks()

        # Prompted Chatgpt on how to make my sword spin around my Player
        if self.slicing:
            self.angle += self.spin_speed * self.game.dt

            if self.angle >= 360:
                self.angle = 360
                self.slicing = False
                self.hide = True

        if not self.slicing:
            if now - self.last_slice >= self.slice_cooldown:
                self.can_slice = True

        player_pos = self.game.player.pos

        offset = vec(0, -self.radius)
        offset.rotate_ip(self.angle)

        self.image = pg.transform.rotate(self.original_image, -self.angle)

        self.rect = self.image.get_rect(center=player_pos + offset)

        # This just puts the sword off screen so that when you are not attacking you don't see it
        if self.hide:
            self.rect = self.image.get_rect(center=(-5000, -5000))
        else:
            pass

        # Decreases cooldown for slicing the more kills you have
        if self.game.player.kills % 5 == 0:
            self.slice_cooldown = 1250 - (self.game.player.kills//5) * 20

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