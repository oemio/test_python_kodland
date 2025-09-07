import pgzrun, random, math
from pgzero.actor import Actor
from pygame import Rect

TITLE, WIDTH, HEIGHT = "TESTE_PYTHON_KODLAND", 800, 600
GRAVITY, JUMP_STRENGTH, PLAYER_SPEED = 0.5, -12, 3

# ----------------------------
class GameState:
    def __init__(self):
        self.current, self.sound_enabled, self.score, self.game_time = "menu", True, 0, 0

# ----------------------------
class Player:
    def __init__(self,x,y):
        self.actor=Actor("player_idle",(x,y))
        self.vx=self.vy=0; self.on_ground=True; self.facing_right=True; self.moving=False
        self.anim_timer=self.anim_frame=0
        self.images_idle=["player_idle"]; self.images_walk=["player_walk_a","player_walk_b"]
        self.images_jump=["player_jump"]
        self.hitbox=Rect(x-10,y-10,32,48)
    def update(self):
        self.vx=PLAYER_SPEED*(keyboard.right-keyboard.left)
        self.facing_right=keyboard.right or self.facing_right
        self.moving=bool(self.vx)
        if keyboard.space and self.on_ground:self.vy=JUMP_STRENGTH; self.on_ground=False; sounds.jump.play() if game_state.sound_enabled else None
        self.vy+=GRAVITY
        self.actor.x+=self.vx; self.actor.y+=self.vy
        if self.actor.y>=HEIGHT-124:self.actor.y=HEIGHT-124; self.vy=0; self.on_ground=True
        self.actor.x=max(0,min(WIDTH,self.actor.x))
        self.hitbox.center=self.actor.pos
        self.anim_timer+=1
        if self.anim_timer>=10:self.anim_timer=0; self.anim_frame+=1
        self.actor.image=(self.images_walk[self.anim_frame%len(self.images_walk)] if self.moving else self.images_jump[0] if not self.on_ground else self.images_idle[0])
        self.actor.flip_x=not self.facing_right
    def draw(self):self.actor.draw()

# ----------------------------
class Enemy:
    def __init__(self,x,left,right,image="slime_reset",y=None):
        y=HEIGHT-124 if y is None else y
        self.actor=Actor(image,(x,y)); self.left,self.right=left,right
        self.speed,self.dir=1,1; self.anim_timer=self.anim_frame=0
        self.images=[image]
        self.hitbox=Rect(x-10,y-10,32,32)
    def update(self):
        self.actor.x+=self.speed*self.dir
        if self.actor.x<=self.left or self.actor.x>=self.right:self.dir*=-1
        self.hitbox.center=self.actor.pos
        self.anim_timer+=1
        if self.anim_timer>=10:self.anim_timer=0; self.anim_frame+=1; self.actor.image=self.images[self.anim_frame%len(self.images)]
    def draw(self):self.actor.draw()

class Bat(Enemy):
    def __init__(self,x,left,right,y):
        super().__init__(x,left,right,"bat_rest",y)
        self.speed=2; self.hover_timer=0; self.images=["bat_fly_a","bat_fly_b","bat_rest"]
        self.hitbox=Rect(x-10,y-6,32,24)
    def update(self):
        self.hover_timer+=0.2
        self.actor.y+=math.sin(self.hover_timer)*2
        super().update()

class Slime(Enemy):
    def __init__(self,x,left,right):
        super().__init__(x,left,right,"slime_reset")
        self.speed=1.5; self.images=["slime_walk_a","slime_walk_b","slime_reset"]

# ----------------------------
class Crystal:
    def __init__(self,x,y):
        self.actor=Actor("crystal_front",(x,y)); self.collected=False; self.rotation_timer=0
        self.images=["crystal_front","crystal_side"]; self.hitbox=Rect(x-8,y-8,16,16)
    def update(self):
        if not self.collected:
            self.rotation_timer+=1
            if self.rotation_timer%20==0:self.actor.image=self.images[(self.rotation_timer//20)%len(self.images)]
            self.hitbox.center=self.actor.pos
    def draw(self):self.actor.draw() if not self.collected else None

# ----------------------------
def create_enemies():return [Bat(200,150,400,300),Bat(500,450,650,250),Slime(300,250,500),Slime(600,550,750)]
game_state=GameState()
player=Player(100,HEIGHT-124)
enemies=create_enemies()
crystals=[Crystal(random.randint(50,WIDTH-50),random.randint(200,HEIGHT-150)) for _ in range(5)]

# ----------------------------
def draw_menu():
    screen.fill("black")
    screen.draw.text("TESTE_PYTHON_KODLAND",center=(WIDTH//2,150),fontsize=48,color="cyan")
    bw,bh=200,50
    buttons=[("START GAME",250,"darkgreen"),("SOUND: "+("ON" if game_state.sound_enabled else "OFF"),320,"darkblue" if game_state.sound_enabled else "darkred"),("QUIT",390,"darkred")]
    for text,y,color in buttons:
        rect=Rect(WIDTH//2-bw//2,y,bw,bh); screen.draw.filled_rect(rect,color); screen.draw.text(text,center=rect.center,fontsize=24,color="white")

def draw_game():
    screen.fill("darkblue"); screen.draw.filled_rect(Rect(0,HEIGHT-100,WIDTH,100),"brown")
    player.draw(); [e.draw() for e in enemies]; [c.draw() for c in crystals]
    screen.draw.text(f"Crystals: {game_state.score}",(10,10),fontsize=32,color="white")
    screen.draw.text("SPACE: Jump, Arrow Keys: Move",(10,HEIGHT-30),fontsize=20,color="white")

def update():
    if game_state.current=="playing":
        game_state.game_time+=1; player.update(); [e.update() for e in enemies]; [c.update() for c in crystals]
        for e in enemies:
            if player.hitbox.colliderect(e.hitbox): game_state.current="game_over"; sounds.hit.play() if game_state.sound_enabled else None
        for c in crystals:
            if not c.collected and player.hitbox.colliderect(c.hitbox): c.collected=True; game_state.score+=1; sounds.collect.play() if game_state.sound_enabled else None
        if game_state.score>=5:game_state.current="game_over"

def draw():
    if game_state.current=="menu":draw_menu()
    elif game_state.current=="playing":draw_game()
    elif game_state.current=="game_over":
        screen.fill("black"); result="YOU WIN!" if game_state.score>=5 else "GAME OVER!"
        screen.draw.text(result,center=(WIDTH//2,HEIGHT//2-50),fontsize=48,color="cyan")
        screen.draw.text(f"Final Score: {game_state.score}",center=(WIDTH//2,HEIGHT//2),fontsize=32,color="white")
        screen.draw.text("Press R to restart or ESC for menu",center=(WIDTH//2,HEIGHT//2+50),fontsize=24,color="white")

def on_mouse_down(pos):
    if game_state.current=="menu":
        buttons=[(250,"START GAME"),(320,"SOUND"),(390,"QUIT")]
        for y,text in buttons:
            rect=Rect(WIDTH//2-100,y,200,50)
            if rect.collidepoint(pos):
                if text=="START GAME":reset_game(); game_state.current="playing"
                elif text=="SOUND":game_state.sound_enabled=not game_state.sound_enabled
                elif text=="QUIT":exit()

def on_key_down(key):
    if game_state.current=="game_over":
        if key==keys.R:reset_game(); game_state.current="playing"
        elif key==keys.ESCAPE:game_state.current="menu"

def reset_game():
    global player,enemies,crystals
    game_state.score=game_state.game_time=0
    player=Player(100,HEIGHT-124); enemies=create_enemies()
    for c in crystals:c.collected=False

music.play("background") 
pgzrun.go()
