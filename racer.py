import pygame
import sys
import random
import time

pygame.init()

FPS = 60
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 40, 40)
BLUE = (40, 100, 220)
GRAY = (60, 60, 60)
YELLOW = (255, 215, 0)
ORANGE = (255, 140, 0)
CYAN = (0, 220, 220)

PLAYER_SPEED = 5
ENEMY_BASE_SPEED = 5
SCORE = 0
COINS_COLLECTED = 0
N_COINS_FOR_SPEEDUP = 10  # Каждые N очков монет скорость врага увеличивается

font_large = pygame.font.SysFont("Verdana", 48, bold=True)
font_small = pygame.font.SysFont("Verdana", 20, bold=True)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Racer - Practice 11")
clock = pygame.time.Clock()


class Enemy(pygame.sprite.Sprite):
    """Встречный автомобиль, скорость которого растёт при сборе N монет."""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((44, 80))
        self.image.fill(RED)
        pygame.draw.rect(self.image, BLACK, (5, 12, 34, 18))
        self.rect = self.image.get_rect()
        self.reset_position()

    def reset_position(self):
        self.rect.center = (random.randint(40, SCREEN_WIDTH - 40), -50)

    def move(self, current_speed):
        global SCORE
        self.rect.move_ip(0, current_speed)
        if self.rect.top > SCREEN_HEIGHT:
            SCORE += 1
            self.reset_position()


class Player(pygame.sprite.Sprite):
    """Автомобиль игрока."""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((44, 80))
        self.image.fill(BLUE)
        pygame.draw.rect(self.image, WHITE, (5, 15, 34, 18))
        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80)

    def move(self):
        pressed_keys = pygame.key.get_pressed()
        if pressed_keys[pygame.K_LEFT] and self.rect.left > 15:
            self.rect.move_ip(-PLAYER_SPEED, 0)
        if pressed_keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH - 15:
            self.rect.move_ip(PLAYER_SPEED, 0)


class Coin(pygame.sprite.Sprite):
    """Монета со случайным весом (1, 3 или 5)."""
    def __init__(self):
        super().__init__()
        self.weight = 1
        self.respawn()

    def respawn(self):
        # Генерация случайного веса монеты
        self.weight = random.choices([1, 3, 5], weights=[65, 25, 10])[0]

        if self.weight == 1:
            radius, color = 12, YELLOW
        elif self.weight == 3:
            radius, color = 15, ORANGE
        else:
            radius, color = 18, CYAN

        self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (radius, radius), radius)
        pygame.draw.circle(self.image, BLACK, (radius, radius), radius, 2)

        val_text = font_small.render(str(self.weight), True, BLACK)
        self.image.blit(val_text, val_text.get_rect(center=(radius, radius)))

        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(40, SCREEN_WIDTH - 40), random.randint(-300, -40))

    def move(self, speed):
        self.rect.move_ip(0, speed)
        if self.rect.top > SCREEN_HEIGHT:
            self.respawn()


def draw_road():
    screen.fill(GRAY)
    pygame.draw.line(screen, YELLOW, (15, 0), (15, SCREEN_HEIGHT), 4)
    pygame.draw.line(screen, YELLOW, (SCREEN_WIDTH - 15, 0), (SCREEN_WIDTH - 15, SCREEN_HEIGHT), 4)
    for y in range(0, SCREEN_HEIGHT, 60):
        pygame.draw.rect(screen, WHITE, (SCREEN_WIDTH // 2 - 3, y + 10, 6, 30))


def main():
    global COINS_COLLECTED

    player = Player()
    enemy = Enemy()
    coin = Coin()

    enemies = pygame.sprite.Group(enemy)
    coins = pygame.sprite.Group(coin)
    all_sprites = pygame.sprite.Group(player, enemy, coin)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Увеличение скорости врага каждые N_COINS_FOR_SPEEDUP очков монет
        enemy_speed = ENEMY_BASE_SPEED + (COINS_COLLECTED // N_COINS_FOR_SPEEDUP)

        player.move()
        enemy.move(enemy_speed)
        coin.move(ENEMY_BASE_SPEED)

        # Сбор монеты с учётом её веса
        if pygame.sprite.spritecollideany(player, coins):
            COINS_COLLECTED += coin.weight
            coin.respawn()

        if pygame.sprite.spritecollideany(player, enemies):
            screen.fill(RED)
            game_over_text = font_large.render("GAME OVER", True, WHITE)
            screen.blit(game_over_text, game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
            pygame.display.update()
            time.sleep(2)
            pygame.quit()
            sys.exit()

        draw_road()
        for entity in all_sprites:
            screen.blit(entity.image, entity.rect)

        score_surf = font_small.render(f"Score: {SCORE}", True, WHITE)
        coins_surf = font_small.render(f"Coins: {COINS_COLLECTED}", True, YELLOW)
        speed_surf = font_small.render(f"Speed: {enemy_speed}", True, CYAN)

        screen.blit(score_surf, (25, 10))
        screen.blit(coins_surf, (SCREEN_WIDTH - coins_surf.get_width() - 25, 10))
        screen.blit(speed_surf, (25, 36))

        pygame.display.update()
        clock.tick(FPS)


if __name__ == "__main__":
    main()