import pygame
import sys

# Config
WIDTH, HEIGHT = 900, 480
FPS = 60
GROUND_Y = HEIGHT - 60
GRAVITY = 0.9

# Player settings
PLAYER_W, PLAYER_H = 50, 80
MOVE_SPEED = 5
JUMP_VEL = -15
MAX_HEALTH = 100
ATTACK_RANGE = 40
ATTACK_WIDTH = 40
ATTACK_HEIGHT = 24
ATTACK_DAMAGE = 15
ATTACK_DURATION = 12   # frames active
ATTACK_COOLDOWN = 30   # frames between attacks
HURT_INVULN = 18       # frames of invulnerability after hit
KNOCKBACK = 8

# Colors
BG = (30, 30, 40)
GROUND_COLOR = (50, 50, 60)
P1_COLOR = (80, 180, 255)
P2_COLOR = (255, 120, 120)
HP_BG = (70, 70, 70)
HP_FILL1 = (30, 200, 170)
HP_FILL2 = (230, 80, 80)
TEXT_COLOR = (235, 235, 235)
ATTACK_COLOR = (255, 220, 120)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2-Player Fight - Short Demo")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 32)
big_font = pygame.font.SysFont(None, 64)

def draw_text(s, f, color, x, y, center=False):
    surf = f.render(s, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surf, rect)

class Fighter:
    def __init__(self, x, color, controls):
        self.rect = pygame.Rect(x, GROUND_Y - PLAYER_H, PLAYER_W, PLAYER_H)
        self.color = color
        self.vx = 0
        self.vy = 0
        self.on_ground = True
        self.facing = 1  # 1 = right, -1 = left
        self.health = MAX_HEALTH
        self.attack_timer = 0
        self.cooldown = 0
        self.hurt_timer = 0
        self.controls = controls
        self.hit_this_attack = False

    def apply_input(self, keys):
        self.vx = 0
        if keys[self.controls['left']]:
            self.vx = -MOVE_SPEED
            self.facing = -1
        if keys[self.controls['right']]:
            self.vx = MOVE_SPEED
            self.facing = 1
        if keys[self.controls['jump']] and self.on_ground:
            self.vy = JUMP_VEL
            self.on_ground = False
        if keys[self.controls['attack']]:
            self.try_attack()

    def try_attack(self):
        if self.cooldown == 0 and self.attack_timer == 0:
            self.attack_timer = ATTACK_DURATION
            self.cooldown = ATTACK_COOLDOWN
            self.hit_this_attack = False

    def update_physics(self):
        self.vy += GRAVITY
        # cap falling speed
        if self.vy > 25:
            self.vy = 25
        self.rect.x += int(self.vx)
        self.rect.y += int(self.vy)

        # floor collision
        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.vy = 0
            self.on_ground = True
        else:
            self.on_ground = False

        # keep inside screen
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH

    def update_timers(self):
        if self.attack_timer > 0:
            self.attack_timer -= 1
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.hurt_timer > 0:
            self.hurt_timer -= 1

    def get_attack_hitbox(self):
        if self.attack_timer > 0:
            if self.facing == 1:
                ax = self.rect.right
            else:
                ax = self.rect.left - ATTACK_WIDTH
            ay = self.rect.centery - ATTACK_HEIGHT // 2
            return pygame.Rect(ax, ay, ATTACK_WIDTH, ATTACK_HEIGHT)
        return None

    def draw(self, surf):
        # flicker while hurt
        if self.hurt_timer > 0 and (self.hurt_timer // 3) % 2 == 0:
            draw_rect = pygame.Rect(self.rect)
            pygame.draw.rect(surf, (180, 180, 180), draw_rect)
        else:
            pygame.draw.rect(surf, self.color, self.rect)
        # attack hitbox
        hitbox = self.get_attack_hitbox()
        if hitbox:
            pygame.draw.rect(surf, ATTACK_COLOR, hitbox)

    def take_hit(self, damage, source_facing):
        if self.hurt_timer > 0:
            return False
        self.health -= damage
        self.hurt_timer = HURT_INVULN
        # knockback
        kb = KNOCKBACK if source_facing == 1 else -KNOCKBACK
        self.vx = kb
        return True

def reset_round(p1, p2):
    p1.rect.topleft = (80, GROUND_Y - PLAYER_H)
    p1.vx = p1.vy = 0
    p1.health = MAX_HEALTH
    p1.attack_timer = p1.cooldown = p1.hurt_timer = 0
    p1.facing = 1
    p1.hit_this_attack = False

    p2.rect.topleft = (WIDTH - 80 - PLAYER_W, GROUND_Y - PLAYER_H)
    p2.vx = p2.vy = 0
    p2.health = MAX_HEALTH
    p2.attack_timer = p2.cooldown = p2.hurt_timer = 0
    p2.facing = -1
    p2.hit_this_attack = False

# Controls mapping
p1_controls = {'left': pygame.K_a, 'right': pygame.K_d, 'jump': pygame.K_w, 'attack': pygame.K_f}
p2_controls = {'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'jump': pygame.K_UP, 'attack': pygame.K_k}

p1 = Fighter(80, P1_COLOR, p1_controls)
p2 = Fighter(WIDTH - 80 - PLAYER_W, P2_COLOR, p2_controls)

ROUND_TIME = 60  # seconds
round_time_left = ROUND_TIME
round_active = True
winner = None

reset_round(p1, p2)

def draw_ui():
    # ground
    pygame.draw.rect(screen, GROUND_COLOR, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
    # health bars
    margin = 12
    bar_w = WIDTH // 3
    bar_h = 20
    # p1
    hp1_rect_bg = pygame.Rect(margin, margin, bar_w, bar_h)
    pygame.draw.rect(screen, HP_BG, hp1_rect_bg)
    hp1_fill_w = int(bar_w * max(0, p1.health) / MAX_HEALTH)
    pygame.draw.rect(screen, HP_FILL1, (margin, margin, hp1_fill_w, bar_h))
    draw_text("Player 1", font, TEXT_COLOR, margin, margin + bar_h + 4)
    # p2
    hp2_rect_bg = pygame.Rect(WIDTH - margin - bar_w, margin, bar_w, bar_h)
    pygame.draw.rect(screen, HP_BG, hp2_rect_bg)
    hp2_fill_w = int(bar_w * max(0, p2.health) / MAX_HEALTH)
    pygame.draw.rect(screen, HP_FILL2, (WIDTH - margin - bar_w, margin, hp2_fill_w, bar_h))
    draw_text("Player 2", font, TEXT_COLOR, WIDTH - margin - bar_w, margin + bar_h + 4)
    # timer
    tm = int(round_time_left)
    draw_text(f"Time: {tm}", font, TEXT_COLOR, WIDTH // 2 - 30, margin)
    # instructions
    draw_text("P1: A/D move, W jump, F attack  |  P2: ←/→ move, ↑ jump, K attack  |  R restart", font, TEXT_COLOR, 12, HEIGHT - 28)

def check_attacks(attacker, defender):
    hitbox = attacker.get_attack_hitbox()
    if hitbox and attacker.attack_timer > 0 and not attacker.hit_this_attack:
        if hitbox.colliderect(defender.rect):
            # apply hit
            did_hit = defender.take_hit(ATTACK_DAMAGE, attacker.facing)
            attacker.hit_this_attack = True
            return did_hit
    return False

def end_round(winner_name):
    global round_active, winner
    round_active = False
    winner = winner_name

# Main loop
running = True
while running:
    dt = clock.tick(FPS) / 1000.0
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_r:
                round_active = True
                round_time_left = ROUND_TIME
                winner = None
                reset_round(p1, p2)

    if round_active:
        # update timer
        round_time_left -= dt
        if round_time_left <= 0:
            # decide by remaining health
            round_time_left = 0
            if p1.health > p2.health:
                end_round("Player 1")
            elif p2.health > p1.health:
                end_round("Player 2")
            else:
                end_round("Draw")

        # inputs
        p1.apply_input(keys)
        p2.apply_input(keys)

        # physics
        p1.update_physics()
        p2.update_physics()

        # update attack timers
        p1.update_timers()
        p2.update_timers()

        # check attacks (both can hit same frame)
        check_attacks(p1, p2)
        check_attacks(p2, p1)

        # check deaths
        if p1.health <= 0:
            end_round("Player 2")
        if p2.health <= 0:
            end_round("Player 1")

    # draw
    screen.fill(BG)
    draw_ui()
    p1.draw(screen)
    p2.draw(screen)

    # round result overlay
    if not round_active:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 10, 10, 150))
        screen.blit(overlay, (0, 0))
        if winner == "Draw":
            draw_text("Draw!", big_font, TEXT_COLOR, WIDTH // 2, HEIGHT // 2 - 20, center=True)
        else:
            draw_text(f"{winner} Wins!", big_font, TEXT_COLOR, WIDTH // 2, HEIGHT // 2 - 20, center=True)
        draw_text("Press R to restart or Esc to quit", font, TEXT_COLOR, WIDTH // 2, HEIGHT // 2 + 40, center=True)

    pygame.display.flip()

pygame.quit()
sys.exit()
