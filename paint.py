import pygame
import sys
import math

pygame.init()

WIDTH, HEIGHT = 960, 650
TOOLBAR_HEIGHT = 70
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (225, 225, 225)
DARK_GRAY = (110, 110, 110)
ACTIVE_BG = (60, 130, 210)

PALETTE = [
    (0, 0, 0),       # Чёрный
    (220, 40, 40),   # Красный
    (40, 180, 70),   # Зелёный
    (40, 90, 220),   # Синий
    (255, 200, 0),   # Жёлтый
    (255, 130, 0),   # Оранжевый
    (150, 50, 200),  # Фиолетовый
]

TOOLS = ["Pencil", "Rect", "Circle", "Square", "R-Tri", "Eq-Tri", "Rhombus", "Eraser"]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint - Practice 11")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 14, bold=True)


def draw_shape(surface, tool, color, start_pos, end_pos, width=3):
    """Отрисовка всех геометрических фигур."""
    x1, y1 = start_pos
    x2, y2 = end_pos

    if tool == "Rect":
        rect = pygame.Rect(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))
        pygame.draw.rect(surface, color, rect, width)

    elif tool == "Square":
        # Квадрат с длиной стороны по меньшей из осей
        side = min(abs(x2 - x1), abs(y2 - y1))
        left = x1 if x2 >= x1 else x1 - side
        top = y1 if y2 >= y1 else y1 - side
        pygame.draw.rect(surface, color, (left, top, side, side), width)

    elif tool == "Circle":
        radius = int(math.hypot(x2 - x1, y2 - y1))
        if radius > 0:
            pygame.draw.circle(surface, color, start_pos, radius, min(width, radius))

    elif tool == "R-Tri":
        # Прямоугольный треугольник
        points = [(x1, y1), (x1, y2), (x2, y2)]
        pygame.draw.polygon(surface, color, points, width)

    elif tool == "Eq-Tri":
        # Равносторонний треугольник
        side = abs(x2 - x1)
        height = side * (math.sqrt(3) / 2)
        direction_y = 1 if y2 >= y1 else -1
        mid_x = (x1 + x2) / 2
        points = [(x1, y1), (x2, y1), (mid_x, y1 + direction_y * height)]
        pygame.draw.polygon(surface, color, points, width)

    elif tool == "Rhombus":
        # Ромб по серединам сторон ограничивающего прямоугольника
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        points = [(mid_x, y1), (x2, mid_y), (mid_x, y2), (x1, mid_y)]
        pygame.draw.polygon(surface, color, points, width)


def main():
    canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
    canvas.fill(WHITE)

    current_tool = "Pencil"
    current_color = BLACK
    brush_size = 4

    drawing = False
    start_pos = None
    last_pos = None

    tool_buttons = [(name, pygame.Rect(15 + i * 82, 18, 76, 34)) for i, name in enumerate(TOOLS)]
    color_buttons = [(col, pygame.Rect(695 + i * 36, 20, 30, 30)) for i, col in enumerate(PALETTE)]

    while True:
        mouse_pos = pygame.mouse.get_pos()
        canvas_pos = (mouse_pos[0], mouse_pos[1] - TOOLBAR_HEIGHT)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if mouse_pos[1] < TOOLBAR_HEIGHT:
                    for name, rect in tool_buttons:
                        if rect.collidepoint(mouse_pos):
                            current_tool = name
                    for col, rect in color_buttons:
                        if rect.collidepoint(mouse_pos):
                            current_color = col
                else:
                    drawing = True
                    start_pos = canvas_pos
                    last_pos = canvas_pos

            elif event.type == pygame.MOUSEMOTION and drawing:
                if mouse_pos[1] >= TOOLBAR_HEIGHT:
                    if current_tool == "Pencil":
                        pygame.draw.line(canvas, current_color, last_pos, canvas_pos, brush_size)
                        pygame.draw.circle(canvas, current_color, canvas_pos, brush_size // 2)
                        last_pos = canvas_pos
                    elif current_tool == "Eraser":
                        pygame.draw.line(canvas, WHITE, last_pos, canvas_pos, brush_size * 4)
                        pygame.draw.circle(canvas, WHITE, canvas_pos, brush_size * 2)
                        last_pos = canvas_pos

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
                if current_tool not in ("Pencil", "Eraser"):
                    draw_shape(canvas, current_tool, current_color, start_pos, canvas_pos, brush_size)
                drawing = False
                start_pos = None
                last_pos = None

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
                canvas.fill(WHITE)

        screen.fill(WHITE)
        screen.blit(canvas, (0, TOOLBAR_HEIGHT))

        if drawing and current_tool not in ("Pencil", "Eraser") and start_pos:
            screen_start = (start_pos[0], start_pos[1] + TOOLBAR_HEIGHT)
            draw_shape(screen, current_tool, current_color, screen_start, mouse_pos, brush_size)

        pygame.draw.rect(screen, GRAY, (0, 0, WIDTH, TOOLBAR_HEIGHT))
        pygame.draw.line(screen, DARK_GRAY, (0, TOOLBAR_HEIGHT), (WIDTH, TOOLBAR_HEIGHT), 2)

        for name, rect in tool_buttons:
            bg = ACTIVE_BG if current_tool == name else WHITE
            fg = WHITE if current_tool == name else BLACK
            pygame.draw.rect(screen, bg, rect, border_radius=5)
            pygame.draw.rect(screen, DARK_GRAY, rect, 1, border_radius=5)
            label = font.render(name, True, fg)
            screen.blit(label, label.get_rect(center=rect.center))

        for col, rect in color_buttons:
            pygame.draw.rect(screen, col, rect)
            border_color = ACTIVE_BG if current_color == col else DARK_GRAY
            pygame.draw.rect(screen, border_color, rect, 3 if current_color == col else 1)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()