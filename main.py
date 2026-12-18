# This file was created by: Aston
# Content inspiered by: Chris Cozort
# I do solemnly swear to create concise and informative comments

'''
The game engin consists of three (four) basic components:
Input - keys, buttons, voice, mouse, touch, movement, joystick
Process - input processed (direction of control, magnitude)
Output - draw new frames, sound, haptics
(Store)

GOALS: Defeat all the enemies and get to the endpoint
RULES: Don't die or run out of time
FEEDBACK: Damage, sound, enemies
FREEDOM: Open world
'''

import pygame as pg
from os import path
from settings import *
from sprites import *
from utils import *
from pytmx.util_pygame import load_pygame
from math import radians

# Blueprint for the whole game
class Game:
    def __init__(self):
        # Initializes the attributes needed for the game, screen and clock
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        self.clock = pg.time.Clock()
        self.running = True
        self.playing = True
        self.boss_spawned = False
        self.lost = False
        self.won = False

    def load_data(self, map):
        # Loads all the sprites and sounds(don't have any yet)
        self.game_dir = path.dirname(__file__)
        self.game_save_dir = path.join(self.game_dir, "highscore.txt")
        self.img_dir = path.join(self.game_dir, "images")
        self.snd_dir = path.join(self.game_dir, "sounds")
        self.map = Map(path.join(self.game_dir, map))

        self.slice_sound = pg.mixer.Sound(path.join(self.snd_dir, "slice_sound.mp3"))
        self.arrow_sound = pg.mixer.Sound(path.join(self.snd_dir, "arrow_sound.mp3"))

        # If the file doesn't exist then it creates it other wise nothing happens
        try:
            with open(self.game_save_dir, "x", encoding = "utf-8") as file:
                file.write("Hello World!")
            print("File created")
        except FileExistsError:
            print("File already exists. No action take.")

        # Sees if there is a highscore, if not then it sets it to 0
        with open(self.game_save_dir, "r") as f:
            try:
                self.highscore = int(f.read())
            except:
                self.highscore = 0
                print("Highscore is 0!")

    def setup(self):
        # Creates the map, including the player, and all of the groups
        self.load_data("level1.txt")
        self.all_sprites = AllSprites()
        self.collision_sprites = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_tiles = pg.sprite.Group()
        self.all_arrows = pg.sprite.Group()
        self.all_zombies = pg.sprite.Group()
        self.all_missiles = pg.sprite.Group()

        # Map
        map_dir = path.join(self.img_dir, "map.tmx")
        tmx_map = load_pygame(map_dir)

        # Collision Tiles
        for x,y, surf in tmx_map.get_layer_by_name("Level").tiles():
            Tile((x * 16, y * 16), surf, [self.all_sprites, self.collision_sprites])

        # BG Tiles
        for x,y, surf in tmx_map.get_layer_by_name("BG").tiles():
                Tile((x * 16, y * 16), surf, self.all_sprites)

        # Objects
        for obj in tmx_map.get_layer_by_name("Entities"):
            if obj.name == "Player":
                self.player = Player(self, obj.x, obj.y)
                self.sword = Sword(self)
            else:
                Mob(self, obj.x, obj.y)

        # plays bg music
        pg.mixer.music.load(path.join(self.snd_dir, "bg_music.mp3"))
        pg.mixer.music.set_volume(0.5)
        pg.mixer.music.play(loops = -1)

    def run(self):
        # Keeps the game running
        while self.running:
            self.dt = self.clock.tick(FPS) / 1000
            self.events() # Gets player input
            self.update() # Updates the game
            self.draw() # Draws sprites
    
    def events(self):
        # Checks if we want to exit the game
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.player.score > self.highscore:
                    with open(path.join(self.game_dir, self.game_save_dir), "w") as f:
                        f.write(str(self.player.score))
                if self.playing:
                    self.playing = False
                self.running = False
            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if self.sword.can_slice:
                        self.slice_sound.play()
                        self.sword.can_slice = False
                        self.sword.last_slice = pg.time.get_ticks()
                        self.sword.slicing = True
                        self.sword.can_hit = True
                        self.sword.hide = False
                        self.sword.angle = 0
                if event.button == 3:
                    if self.player.can_shoot:
                        self.arrow_sound.play()
                        self.player.can_shoot = False
                        direction = vec(event.pos[0]-512.5, event.pos[1]-395).normalize()
                        Arrow(self, vec(self.player.pos.x-12, self.player.pos.y-12), direction, -radians(360))
                        Arrow(self, vec(self.player.pos.x-12, self.player.pos.y-12), direction, 0)
                        Arrow(self, vec(self.player.pos.x-12, self.player.pos.y-12), direction, radians(360))
                        self.player.last_shot = pg.time.get_ticks()

    def update(self):
        # This block of code handles processing of changes based on input
        self.all_sprites.update()
        if not self.all_zombies and not self.boss_spawned:
            Boss(self, 1775, 2000)
            self.boss_spawned = True

    def draw_text(self, text, size, color, x, y):
        # Draw text on screen anywhere
        font_name = pg.font.match_font("arial")
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x, y)
        self.screen.blit(text_surface, text_rect)
    
    def draw(self):
        # Draws all the sprites
        self.all_sprites.custom_draw(self.player)
        if self.lost:
            self.screen.fill(BLACK)
            self.draw_text("GAME OVER", 24, RED, WIDTH/2, HEIGHT/2)
        
        if self.won:
            self.screen.fill(BLACK)
            self.draw_text("GOOD JOB YOU WON", 24, GREEN, WIDTH/2, HEIGHT/2)
        pg.display.flip()

if __name__ == "__main__":
    g = Game()

while g.running:
    g.setup()
    g.run()

pg.quit()