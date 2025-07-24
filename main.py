import pygame
import pygame_gui
import numpy as np
import math
import sys

pygame.init()
screen = pygame.display.set_mode((800, 800))
pygame.display.set_caption("2x2 Matrix Transform Demo")
clock = pygame.time.Clock()
manager = pygame_gui.UIManager((800, 800))

OFFSET = np.array([400, 400])    # origin at center
AXIS_LEN = 300

points = np.array([
    [-100, -100],
    [100, -100],
    [100, 100],
    [-100, 100]
])

def draw_cartesian_axes_full(screen, origin, width, height, tick=10, axis_len=300, font=None):
    ox, oy = origin
    # X axis positive
    pygame.draw.line(screen, (255, 0, 0), (ox, oy), (ox + axis_len, oy), 3)
    pygame.draw.polygon(screen, (255, 0, 0), [
        (ox + axis_len, oy),
        (ox + axis_len - 12, oy - 5),
        (ox + axis_len - 12, oy + 5)
    ])
    # X axis negative
    pygame.draw.line(screen, (255, 0, 0), (ox, oy), (ox - axis_len, oy), 3)
    pygame.draw.polygon(screen, (255, 0, 0), [
        (ox - axis_len, oy),
        (ox - axis_len + 12, oy - 5),
        (ox - axis_len + 12, oy + 5)
    ])
    for x in range(tick, axis_len, tick):
        pygame.draw.line(screen, (255,0,0), (ox + x, oy - 4), (ox + x, oy + 4), 1)
        pygame.draw.line(screen, (255,0,0), (ox - x, oy - 4), (ox - x, oy + 4), 1)
    # Y axis positive (down, in Pygame)
    pygame.draw.line(screen, (0, 0, 255), (ox, oy), (ox, oy + axis_len), 3)
    pygame.draw.polygon(screen, (0,0,255), [
        (ox, oy + axis_len),
        (ox - 5, oy + axis_len - 12),
        (ox + 5, oy + axis_len - 12)
    ])
    # Y axis negative (up)
    pygame.draw.line(screen, (0, 0, 255), (ox, oy), (ox, oy - axis_len), 3)
    pygame.draw.polygon(screen, (0,0,255), [
        (ox, oy - axis_len),
        (ox - 5, oy - axis_len + 12),
        (ox + 5, oy - axis_len + 12)
    ])
    for y in range(tick, axis_len, tick):
        pygame.draw.line(screen, (0,0,255), (ox - 4, oy + y), (ox + 4, oy + y), 1)
        pygame.draw.line(screen, (0,0,255), (ox - 4, oy - y), (ox + 4, oy - y), 1)
    pygame.draw.circle(screen, (0,0,0), (ox, oy), 3)
    if font is None:
        font = pygame.font.SysFont("Arial", 22, bold=True)
    x_label = font.render("x", True, (255, 0, 0))
    screen.blit(x_label, (ox + axis_len + 12, oy - 20))
    y_label_pos = oy + axis_len + 2
    if y_label_pos > height - 30:
        y_label_pos = height - 30
    y_label = font.render("y", True, (0, 0, 255))
    screen.blit(y_label, (ox + 10, y_label_pos))
    x_neg_label = font.render("-x", True, (255, 0, 0))
    screen.blit(x_neg_label, (ox - axis_len - 28, oy - 20))
    y_neg_label = font.render("-y", True, (0, 0, 255))
    screen.blit(y_neg_label, (ox + 10, oy - axis_len - 24))

def apply_matrix(points, matrix):
    """Apply a 2x2 matrix to each [x, y] point (each row)."""
    return points @ matrix.T

font = pygame.font.SysFont("Arial", 22, bold=True)
font_green = pygame.font.SysFont("Arial", 20, bold=True)
font_purple = pygame.font.SysFont("Arial", 20, bold=True)
angle_deg = 0
scale = 1.0

# Angle input
angle_entry = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect((600, 20), (80, 30)),
    manager=manager
)
angle_entry.set_text(str(angle_deg))
angle_label = pygame_gui.elements.UILabel(
    relative_rect=pygame.Rect((510, 20), (90, 30)),
    text="Angle (°):",
    manager=manager
)

# Scale input
scale_entry = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect((600, 60), (80, 30)),
    manager=manager
)
scale_entry.set_text(f"{scale:.2f}")
scale_label = pygame_gui.elements.UILabel(
    relative_rect=pygame.Rect((510, 60), (90, 30)),
    text="Scale:",
    manager=manager
)

running = True
while running:
    time_delta = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # Keyboard: arrow keys for angle/scale
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                angle_deg += 5
                angle_entry.set_text(str(angle_deg))
            if event.key == pygame.K_DOWN:
                angle_deg -= 5
                angle_entry.set_text(str(angle_deg))
            if event.key == pygame.K_r:
                angle_deg = 0
                angle_entry.set_text(str(angle_deg))
                scale = 1.0
                scale_entry.set_text(f"{scale:.2f}")
            if event.key == pygame.K_RIGHT:
                scale = min(scale + 0.05, 5.0)
                scale_entry.set_text(f"{scale:.2f}")
            if event.key == pygame.K_LEFT:
                scale = max(scale - 0.05, 0.1)
                scale_entry.set_text(f"{scale:.2f}")
        manager.process_events(event)

    # Read angle from input box if changed
    try:
        new_angle = int(angle_entry.get_text())
        if new_angle != angle_deg:
            angle_deg = new_angle
    except ValueError:
        pass  # Ignore invalid input

    # Read scale from input box if changed
    try:
        new_scale = float(scale_entry.get_text())
        if 0.05 <= new_scale <= 10 and abs(new_scale - scale) > 1e-6:
            scale = new_scale
    except ValueError:
        pass

    theta = math.radians(angle_deg)
    # 1. Rotation matrix
    R = np.array([
        [math.cos(theta), -math.sin(theta)],
        [math.sin(theta),  math.cos(theta)]
    ])
    # 2. Scale matrix
    S = np.array([
        [scale, 0],
        [0, scale]
    ])
    # 先旋转后缩放：result = S @ (R @ v) = S * (R*v) = S*(旋转后点)
    rotated = apply_matrix(points, R)
    transformed_points = apply_matrix(rotated, S)
    # 你也可以换成先缩放后旋转：rotated = apply_matrix(points, S); transformed_points = apply_matrix(rotated, R)

    screen.fill((255, 255, 255))
    draw_cartesian_axes_full(screen, OFFSET, 800, 800, tick=10, axis_len=AXIS_LEN, font=font)

    # --- Draw quadrilaterals ---
    original = points + OFFSET
    transformed = transformed_points + OFFSET
    pygame.draw.polygon(screen, (200, 200, 200), original, 2)
    pygame.draw.polygon(screen, (255, 0, 0), transformed, 2)
    for i in range(len(points)):
        pygame.draw.line(screen, (0, 150, 0), original[i], transformed[i], 1)

    # --- Label vertices ---
    for i, pos in enumerate(original):
        label = font_green.render(f"p{i+1}", True, (0, 180, 0))
        screen.blit(label, (pos[0]+8, pos[1]-24))
    for i, pos in enumerate(transformed):
        label = font_purple.render(f"p{i+1}'", True, (160, 60, 200))
        screen.blit(label, (pos[0]+8, pos[1]+8))

    # --- Info at top left ---
    angle_text = font.render("Angle: ↑/↓ to adjust, R to reset, or input. Scale: ←/→ or input.", True, (50, 50, 50))
    screen.blit(angle_text, (20, 20))

    manager.update(time_delta)
    manager.draw_ui(screen)
    pygame.display.flip()

pygame.quit()
sys.exit()
