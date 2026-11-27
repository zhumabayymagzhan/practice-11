import pygame
import sys
import random

pygame.init()

CELL_SIZE = 25
GRID_WIDTH = 24
GRID_HEIGHT = 20
WIDTH = CELL_SIZE * GRID_WIDTH
HEIGHT = CELL_SIZE * GRID_HEIGHT

BLACK = (20, 20, 20)
GRID_COLOR = (35, 35, 35)
GREEN = (50, 200, 80)
DARK_GREEN = (30, 140, 50)
WALL_COLOR = (120, 120, 130)
WHITE = (255, 255, 255)
FOOD_COLORS = {
    1: (220, 50, 50),    # Обычная еда (+1)
    2: (255, 165, 0),    # Двойная еда (+2)
    3: (180, 70, 255),   # Бонусная еда (+3)
}

FOOD_LIFETIME_MS = 6000  # Еда исчезает через 6 секунд

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake - Practice 11")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 18, bold=True)
big_font = pygame.font.SysFont("Verdana", 42, bold=True)


def create_walls():
    walls = set()
    for x in range(GRID_WIDTH):
        walls.add((x, 0))
        walls.add((x, GRID_HEIGHT - 1))
    for y in range(GRID_HEIGHT):
        walls.add((0, y))
        walls.add((GRID_WIDTH - 1, y))
    return walls


def spawn_food(snake_body, walls):
    """Генерирует еду со случайным весом и временем появления."""
    free_cells = [
        (x, y)
        for x in range(1, GRID_WIDTH - 1)
        for y in range(1, GRID_HEIGHT - 1)
        if (x, y) not in snake_body and (x, y) not in walls
    ]
    pos = random.choice(free_cells)
    weight = random.choices([1, 2, 3], weights=[60, 25, 15])[0]
    spawn_time = pygame.time.get_ticks()
    return {"pos": pos, "weight": weight, "spawn_time": spawn_time}


def game_over_screen(score, level):
    screen.fill(BLACK)
    msg = big_font.render("GAME OVER", True, (220, 50, 50))
    stats = font.render(f"Final Score: {score} | Level: {level}", True, WHITE)
    screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 25)))
    screen.blit(stats, stats.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))
    pygame.display.flip()
    pygame.time.wait(2500)


def main():
    walls = create_walls()
    snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2), (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2)]
    direction = (1, 0)
    next_direction = (1, 0)

    score = 0
    level = 1
    base_speed = 7
    food = spawn_food(snake, walls)

    while True:
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and direction != (0, 1):
                    next_direction = (0, -1)
                elif event.key == pygame.K_DOWN and direction != (0, -1):
                    next_direction = (0, 1)
                elif event.key == pygame.K_LEFT and direction != (1, 0):
                    next_direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                    next_direction = (1, 0)

        direction = next_direction
        head_x, head_y = snake[0]
        new_head = (head_x + direction[0], head_y + direction[1])

        if (
            new_head in walls
            or not (0 <= new_head[0] < GRID_WIDTH)
            or not (0 <= new_head[1] < GRID_HEIGHT)
            or new_head in snake
        ):
            game_over_screen(score, level)
            pygame.quit()
            sys.exit()

        snake.insert(0, new_head)

        # Поедание еды с учётом веса
        if new_head == food["pos"]:
            score += food["weight"]
            level = 1 + score // 4
            food = spawn_food(snake, walls)
        else:
            snake.pop()

        # Проверка таймера исчезновения еды
        if current_time - food["spawn_time"] >= FOOD_LIFETIME_MS:
            food = spawn_food(snake, walls)

        # Отрисовка
        screen.fill(BLACK)
        for x in range(0, WIDTH, CELL_SIZE):
            pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, CELL_SIZE):
            pygame.draw.line(screen, GRID_COLOR, (0, y), (WIDTH, y))

        for wx, wy in walls:
            pygame.draw.rect(screen, WALL_COLOR, (wx * CELL_SIZE, wy * CELL_SIZE, CELL_SIZE, CELL_SIZE))

        fx, fy = food["pos"]
        f_color = FOOD_COLORS[food["weight"]]
        food_rect = pygame.Rect(fx * CELL_SIZE + 2, fy * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(screen, f_color, food_rect, border_radius=5)

        w_label = font.render(str(food["weight"]), True, WHITE)
        screen.blit(w_label, w_label.get_rect(center=food_rect.center))

        for i, (sx, sy) in enumerate(snake):
            color = GREEN if i == 0 else DARK_GREEN
            pygame.draw.rect(screen, color, (sx * CELL_SIZE + 1, sy * CELL_SIZE + 1, CELL_SIZE - 2, CELL_SIZE - 2), border_radius=4)

        time_left = max(0.0, (FOOD_LIFETIME_MS - (current_time - food["spawn_time"])) / 1000)
        hud_text = font.render(f"Score: {score}   Level: {level}   Timer: {time_left:.1f}s", True, WHITE)
        screen.blit(hud_text, (30, 3))

        pygame.display.flip()
        clock.tick(base_speed + (level - 1) * 2)


if __name__ == "__main__":
    main()