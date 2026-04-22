import pygame


WIDTH = 900
HEIGHT = 800
TOOLBAR_HEIGHT = 150
CANVAS_TOP = TOOLBAR_HEIGHT
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (220, 220, 220)
DARK_GRAY = (70, 70, 70)

# Available drawing colors shown in the toolbar.
COLOR_OPTIONS = [
    ("black", (0, 0, 0)),
    ("red", (255, 0, 0)),
    ("green", (0, 200, 0)),
    ("blue", (0, 0, 255)),
    ("yellow", (255, 215, 0)),
    ("purple", (150, 0, 200)),
]


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Paint")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Verdana", 18)
    small_font = pygame.font.SysFont("Verdana", 14)

    # Keep the drawing on a separate canvas so old shapes stay on screen.
    canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
    canvas.fill(WHITE)

    radius = 15
    mode = "blue"
    tool = "brush"
    drawing = False
    last_pos = None
    start_pos = None
    current_pos = None

    # Create color buttons for mouse-based color selection.
    color_buttons = []
    for index, (name, color) in enumerate(COLOR_OPTIONS):
        button_rect = pygame.Rect(20 + index * 55, 92, 38, 30)
        color_buttons.append((name, color, button_rect))

    while True:
        pressed = pygame.key.get_pressed()

        alt_held = pressed[pygame.K_LALT] or pressed[pygame.K_RALT]
        ctrl_held = pressed[pygame.K_LCTRL] or pressed[pygame.K_RCTRL]

        for event in pygame.event.get():
            # Determine if the window was closed or a quit shortcut was used.
            if event.type == pygame.QUIT:
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w and ctrl_held:
                    return
                if event.key == pygame.K_F4 and alt_held:
                    return
                if event.key == pygame.K_ESCAPE:
                    return

                # Keyboard color selection.
                if event.key == pygame.K_r:
                    mode = "red"
                elif event.key == pygame.K_g:
                    mode = "green"
                elif event.key == pygame.K_b:
                    mode = "blue"
                elif event.key == pygame.K_k:
                    mode = "black"
                elif event.key == pygame.K_y:
                    mode = "yellow"
                elif event.key == pygame.K_p:
                    mode = "purple"

                # Keyboard tool selection.
                elif event.key == pygame.K_1:
                    tool = "brush"
                elif event.key == pygame.K_2:
                    tool = "rectangle"
                elif event.key == pygame.K_3:
                    tool = "circle"
                elif event.key == pygame.K_4:
                    tool = "eraser"
                elif event.key == pygame.K_c:
                    canvas.fill(WHITE)
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    radius = min(200, radius + 1)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    radius = max(1, radius - 1)

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Mouse wheel or extra buttons can change the brush radius.
                if event.button == 1:
                    clicked_color = get_clicked_color(event.pos, color_buttons)
                    if clicked_color is not None:
                        mode = clicked_color
                        continue

                    if event.pos[1] >= CANVAS_TOP:
                        drawing = True
                        start_pos = (event.pos[0], event.pos[1] - TOOLBAR_HEIGHT)
                        current_pos = start_pos
                        last_pos = start_pos

                        # For brush and eraser, start drawing immediately.
                        if tool in ("brush", "eraser"):
                            color = get_draw_color(mode, tool)
                            pygame.draw.circle(canvas, color, start_pos, radius)

            if event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and drawing:
                    end_pos = (event.pos[0], event.pos[1] - TOOLBAR_HEIGHT)

                    # Finish the selected shape when the mouse button is released.
                    if tool == "rectangle":
                        draw_rectangle(canvas, get_draw_color(mode, tool), start_pos, end_pos, radius)
                    elif tool == "circle":
                        draw_circle(canvas, get_draw_color(mode, tool), start_pos, end_pos, radius)

                    drawing = False
                    start_pos = None
                    current_pos = None
                    last_pos = None

            if event.type == pygame.MOUSEMOTION and drawing:
                if event.pos[1] >= CANVAS_TOP:
                    position = (event.pos[0], event.pos[1] - TOOLBAR_HEIGHT)
                    current_pos = position

                    # Brush and eraser follow the mouse continuously.
                    if tool in ("brush", "eraser") and last_pos is not None:
                        draw_line_between(
                            canvas,
                            last_pos,
                            position,
                            radius,
                            get_draw_color(mode, tool),
                        )
                        last_pos = position

        screen.fill(GRAY)
        draw_toolbar(screen, font, small_font, tool, mode, radius, color_buttons)
        screen.blit(canvas, (0, TOOLBAR_HEIGHT))

        # Show a preview while the user is dragging a rectangle or circle.
        if drawing and tool in ("rectangle", "circle") and start_pos and current_pos:
            preview = canvas.copy()
            if tool == "rectangle":
                draw_rectangle(preview, get_draw_color(mode, tool), start_pos, current_pos, radius)
            elif tool == "circle":
                draw_circle(preview, get_draw_color(mode, tool), start_pos, current_pos, radius)
            screen.blit(preview, (0, TOOLBAR_HEIGHT))

        pygame.display.flip()
        clock.tick(60)


def get_draw_color(color_mode, tool):
    """Return white for the eraser or the selected drawing color for other tools."""
    if tool == "eraser":
        return WHITE

    for name, color in COLOR_OPTIONS:
        if name == color_mode:
            return color
    return (0, 0, 255)


def get_clicked_color(position, color_buttons):
    """Return the selected color name if a color button was pressed."""
    for name, _color, rect in color_buttons:
        if rect.collidepoint(position):
            return name
    return None


def draw_toolbar(screen, font, small_font, tool, mode, radius, color_buttons):
    """Draw the control area with tool hints, selected tool, and color palette."""
    pygame.draw.rect(screen, DARK_GRAY, (0, 0, WIDTH, TOOLBAR_HEIGHT))

    title = font.render("Paint", True, WHITE)
    info = small_font.render("1 Brush  2 Rectangle  3 Circle  4 Eraser  C Clear", True, WHITE)
    keys = small_font.render("R G B K Y P colors   Left draw   + increase size   - decrease size", True, WHITE)
    status = small_font.render(f"Tool: {tool}   Color: {mode}   Radius: {radius}", True, WHITE)
    screen.blit(title, (15, 10))
    screen.blit(info, (100, 14))
    screen.blit(keys, (100, 40))
    screen.blit(status, (20, 68))

    # Draw clickable color swatches for color selection.
    for name, color, rect in color_buttons:
        pygame.draw.rect(screen, color, rect)
        border_color = WHITE if name == mode else BLACK
        pygame.draw.rect(screen, border_color, rect, 3)

    pygame.draw.line(screen, BLACK, (0, TOOLBAR_HEIGHT - 1), (WIDTH, TOOLBAR_HEIGHT - 1), 2)


def draw_line_between(screen, start, end, width, color):
    """Draw a smooth brush stroke between two points."""
    dx = start[0] - end[0]
    dy = start[1] - end[1]
    iterations = max(abs(dx), abs(dy))

    if iterations == 0:
        pygame.draw.circle(screen, color, start, width)
        return

    for i in range(iterations + 1):
        progress = 1.0 * i / iterations
        anti_progress = 1 - progress
        x = int(anti_progress * start[0] + progress * end[0])
        y = int(anti_progress * start[1] + progress * end[1])
        pygame.draw.circle(screen, color, (x, y), width)


def draw_rectangle(screen, color, start, end, width):
    """Draw a rectangle from the drag start point to the current mouse position."""
    left = min(start[0], end[0])
    top = min(start[1], end[1])
    rect_width = abs(start[0] - end[0])
    rect_height = abs(start[1] - end[1])
    rect = pygame.Rect(left, top, rect_width, rect_height)
    pygame.draw.rect(screen, color, rect, max(1, width // 3))


def draw_circle(screen, color, start, end, width):
    """Draw an ellipse inside the rectangle formed by the drag motion."""
    left = min(start[0], end[0])
    top = min(start[1], end[1])
    circle_width = abs(start[0] - end[0])
    circle_height = abs(start[1] - end[1])

    if circle_width == 0 or circle_height == 0:
        return

    rect = pygame.Rect(left, top, circle_width, circle_height)
    pygame.draw.ellipse(screen, color, rect, max(1, width // 3))


main()
