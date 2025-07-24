import pygame
import pygame_gui
import numpy as np
import math

# ========== MatrixEditor: 2x2矩阵控件 ==========
class MatrixEditor:
    def __init__(self, manager, topleft, shape, cell_size=(60, 28), init_matrix=None, readonly=False):
        self.shape = shape
        self.entries = []
        x0, y0 = topleft
        w, h = cell_size
        for i in range(shape[0]):
            row = []
            for j in range(shape[1]):
                rect = pygame.Rect((x0 + j * (w + 8), y0 + i * (h + 8)), (w, h))
                entry = pygame_gui.elements.UITextEntryLine(relative_rect=rect, manager=manager)
                if readonly:
                    entry.disable()
                row.append(entry)
            self.entries.append(row)
        if init_matrix is not None:
            self.set_matrix(init_matrix)
    def get_matrix(self):
        mat = np.zeros(self.shape)
        for i in range(self.shape[0]):
            for j in range(self.shape[1]):
                try:
                    v = float(self.entries[i][j].get_text())
                except ValueError:
                    v = 0.0
                mat[i,j] = v
        return mat
    def set_matrix(self, mat):
        for i in range(self.shape[0]):
            for j in range(self.shape[1]):
                self.entries[i][j].set_text(f"{mat[i,j]:.3f}")
    def set_readonly(self, readonly=True):
        for row in self.entries:
            for entry in row:
                if readonly:
                    entry.disable()
                else:
                    entry.enable()
    def hide(self):
        for row in self.entries:
            for entry in row:
                entry.hide()
    def show(self):
        for row in self.entries:
            for entry in row:
                entry.show()
    def set_position(self, topleft):
        x0, y0 = topleft
        w = self.entries[0][0].rect.width
        h = self.entries[0][0].rect.height
        for i in range(self.shape[0]):
            for j in range(self.shape[1]):
                self.entries[i][j].set_relative_position((x0 + j * (w + 8), y0 + i * (h + 8)))

# ========== PointsEditor: 顶点编辑控件 ==========
class PointsEditor:
    """
    支持用户输入/修改多点坐标的控件。
    """
    def __init__(self, manager, topleft, init_points, cell_size=(70, 28)):
        self.points = np.array(init_points, dtype=float)
        self.entries = []
        x0, y0 = topleft
        w, h = cell_size
        for i, (x, y) in enumerate(self.points):
            entry_x = pygame_gui.elements.UITextEntryLine(
                relative_rect=pygame.Rect((x0, y0 + i * (h + 4)), (w, h)), manager=manager)
            entry_y = pygame_gui.elements.UITextEntryLine(
                relative_rect=pygame.Rect((x0 + w + 8, y0 + i * (h + 4)), (w, h)), manager=manager)
            entry_x.set_text(str(x))
            entry_y.set_text(str(y))
            self.entries.append((entry_x, entry_y))
    def get_points(self):
        pts = []
        for ex, ey in self.entries:
            try:
                x = float(ex.get_text())
                y = float(ey.get_text())
                pts.append([x, y])
            except ValueError:
                pts.append([0.0, 0.0])
        return np.array(pts)
    def set_points(self, points):
        for (ex, ey), (x, y) in zip(self.entries, points):
            ex.set_text(str(x))
            ey.set_text(str(y))
    def set_readonly(self, readonly=True):
        for ex, ey in self.entries:
            if readonly:
                ex.disable()
                ey.disable()
            else:
                ex.enable()
                ey.enable()

# ========== 其它工具 ==========
def draw_cartesian_axes_full(screen, origin, width, height, tick=10, axis_len=300, font=None):
    ox, oy = origin
    pygame.draw.line(screen, (255, 0, 0), (ox, oy), (ox + axis_len, oy), 3)
    pygame.draw.polygon(screen, (255, 0, 0), [
        (ox + axis_len, oy),
        (ox + axis_len - 12, oy - 5),
        (ox + axis_len - 12, oy + 5)
    ])
    pygame.draw.line(screen, (255, 0, 0), (ox, oy), (ox - axis_len, oy), 3)
    pygame.draw.polygon(screen, (255, 0, 0), [
        (ox - axis_len, oy),
        (ox - axis_len + 12, oy - 5),
        (ox - axis_len + 12, oy + 5)
    ])
    for x in range(tick, axis_len, tick):
        pygame.draw.line(screen, (255,0,0), (ox + x, oy - 4), (ox + x, oy + 4), 1)
        pygame.draw.line(screen, (255,0,0), (ox - x, oy - 4), (ox - x, oy + 4), 1)
    pygame.draw.line(screen, (0, 0, 255), (ox, oy), (ox, oy + axis_len), 3)
    pygame.draw.polygon(screen, (0,0,255), [
        (ox, oy + axis_len),
        (ox - 5, oy + axis_len - 12),
        (ox + 5, oy + axis_len - 12)
    ])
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
    return points @ matrix.T

# ========== 主程序 ==========
pygame.init()
screen = pygame.display.set_mode((950, 850))
pygame.display.set_caption("3x3 Affine Transform Demo")
clock = pygame.time.Clock()
manager = pygame_gui.UIManager((950, 850))

OFFSET = np.array([400, 400])
AXIS_LEN = 300

# UI字体和初始参数
font = pygame.font.SysFont("Arial", 22, bold=True)
font_green = pygame.font.SysFont("Arial", 20, bold=True)
font_purple = pygame.font.SysFont("Arial", 20, bold=True)
angle_deg = 0
scale = 1.0
tx, ty = 0.0, 0.0

# 顶点编辑区
init_points = [
    [-100, -100],
    [100, -100],
    [100, 100],
    [-100, 100]
]
points_editor = PointsEditor(manager, (30, 450), init_points)
points_label = pygame_gui.elements.UILabel(
    pygame.Rect((30, 420, 180, 24)), "Polygon Vertices (x, y):", manager
)
confirm_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((30, 580, 120, 30)),
    text="Confirm Vertices",
    manager=manager
)
current_points = np.array(init_points)

# 角度/缩放
angle_entry = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect((790, 20), (60, 28)), manager=manager
)
angle_entry.set_text(str(angle_deg))
angle_label = pygame_gui.elements.UILabel(
    relative_rect=pygame.Rect((730, 20), (60, 28)), text="Angle", manager=manager
)
scale_entry = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect((790, 54), (60, 28)), manager=manager
)
scale_entry.set_text(f"{scale:.2f}")
scale_label = pygame_gui.elements.UILabel(
    relative_rect=pygame.Rect((730, 54), (60, 28)), text="Scale", manager=manager
)
# 位移输入
tx_entry = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect((790, 100), (60, 28)), manager=manager)
tx_entry.set_text(f"{tx:.2f}")
tx_label = pygame_gui.elements.UILabel(
    relative_rect=pygame.Rect((730, 100), (60, 28)), text="Tx", manager=manager)
ty_entry = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect((790, 134), (60, 28)), manager=manager)
ty_entry.set_text(f"{ty:.2f}")
ty_label = pygame_gui.elements.UILabel(
    relative_rect=pygame.Rect((730, 134), (60, 28)), text="Ty", manager=manager)

# 3x3矩阵显示
rot_editor = MatrixEditor(manager, (30, 120), (3, 3), readonly=True)
scale_editor = MatrixEditor(manager, (200, 120), (3, 3), readonly=True)
trans_editor = MatrixEditor(manager, (370, 120), (3, 3), readonly=True)
comp_editor = MatrixEditor(manager, (540, 120), (3, 3), readonly=True)
rot_label = pygame_gui.elements.UILabel(pygame.Rect((30, 90, 100, 24)), "Rotation", manager)
mul1_label = pygame_gui.elements.UILabel(pygame.Rect((170, 158, 30, 24)), "×", manager)
scale_label2 = pygame_gui.elements.UILabel(pygame.Rect((200, 90, 100, 24)), "Scale", manager)
mul2_label = pygame_gui.elements.UILabel(pygame.Rect((340, 158, 30, 24)), "×", manager)
trans_label = pygame_gui.elements.UILabel(pygame.Rect((370, 90, 100, 24)), "Translation", manager)
eq_label  = pygame_gui.elements.UILabel(pygame.Rect((510, 158, 30, 24)), "=", manager)
comp_label = pygame_gui.elements.UILabel(pygame.Rect((540, 90, 120, 24)), "Transform", manager)

# 用户自定义矩阵和切换勾选框
user_editor = MatrixEditor(manager, (730, 170), (3, 3), readonly=False)
user_label = pygame_gui.elements.UILabel(pygame.Rect((730, 138, 120, 24)), "Custom Matrix", manager)
use_custom_checkbox = pygame_gui.elements.UICheckBox(
    relative_rect=pygame.Rect((730, 220, 160, 36)),
    text="Use Custom Matrix",
    manager=manager
)

reset_pressed = False

# ========== 主循环 ==========
running = True
while running:
    time_delta = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # “确认”按钮事件
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == confirm_button:
                current_points = points_editor.get_points()
        manager.process_events(event)

    # 键盘快捷方式、R键、WASD控制
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        angle_deg += 1
        angle_entry.set_text(str(angle_deg))
    if keys[pygame.K_DOWN]:
        angle_deg -= 1
        angle_entry.set_text(str(angle_deg))
    if keys[pygame.K_RIGHT]:
        scale = min(scale + 0.01, 5.0)
        scale_entry.set_text(f"{scale:.2f}")
    if keys[pygame.K_LEFT]:
        scale = max(scale - 0.01, 0.1)
        scale_entry.set_text(f"{scale:.2f}")
    if keys[pygame.K_r]:
        if not reset_pressed:
            angle_deg = 0
            angle_entry.set_text(str(angle_deg))
            scale = 1.0
            scale_entry.set_text(f"{scale:.2f}")
            tx, ty = 0.0, 0.0
            tx_entry.set_text(f"{tx:.2f}")
            ty_entry.set_text(f"{ty:.2f}")
            points_editor.set_points(init_points)
            current_points = np.array(init_points)
            reset_pressed = True
    else:
        reset_pressed = False
    # WASD for translation
    if keys[pygame.K_s]:
        ty += 1
        ty_entry.set_text(f"{ty:.2f}")
    if keys[pygame.K_w]:
        ty -= 1
        ty_entry.set_text(f"{ty:.2f}")
    if keys[pygame.K_d]:
        tx += 1
        tx_entry.set_text(f"{tx:.2f}")
    if keys[pygame.K_a]:
        tx -= 1
        tx_entry.set_text(f"{tx:.2f}")

    # 输入框读参数
    try:
        new_angle = int(angle_entry.get_text())
        if new_angle != angle_deg:
            angle_deg = new_angle
    except ValueError:
        pass
    try:
        new_scale = float(scale_entry.get_text())
        if 0.05 <= new_scale <= 10 and abs(new_scale - scale) > 1e-6:
            scale = new_scale
    except ValueError:
        pass
    try:
        new_tx = float(tx_entry.get_text())
        if abs(new_tx - tx) > 1e-6:
            tx = new_tx
    except ValueError:
        pass
    try:
        new_ty = float(ty_entry.get_text())
        if abs(new_ty - ty) > 1e-6:
            ty = new_ty
    except ValueError:
        pass

    theta = math.radians(angle_deg)
    R = np.array([
        [math.cos(theta), -math.sin(theta), 0],
        [math.sin(theta),  math.cos(theta), 0],
        [0, 0, 1]
    ])
    S = np.array([
        [scale, 0, 0],
        [0, scale, 0],
        [0, 0, 1]
    ])
    T = np.array([
        [1, 0, tx],
        [0, 1, ty],
        [0, 0, 1]
    ])
    composed = T @ S @ R
    rot_editor.set_matrix(R)
    scale_editor.set_matrix(S)
    trans_editor.set_matrix(T)
    comp_editor.set_matrix(composed)

    use_custom = use_custom_checkbox.is_checked
    if use_custom:
        try:
            active_matrix = user_editor.get_matrix()
        except Exception:
            active_matrix = np.eye(3)
    else:
        active_matrix = composed

    # 齐次化应用变换
    homog = np.hstack([current_points, np.ones((current_points.shape[0], 1))])
    transformed_points = (homog @ active_matrix.T)[:, :2]

    screen.fill((255, 255, 255))
    draw_cartesian_axes_full(screen, OFFSET, 950, 850, tick=10, axis_len=AXIS_LEN, font=font)

    original = current_points + OFFSET
    transformed = transformed_points + OFFSET
    pygame.draw.polygon(screen, (200, 200, 200), original, 2)
    pygame.draw.polygon(screen, (255, 0, 0), transformed, 2)
    for i in range(len(current_points)):
        pygame.draw.line(screen, (0, 150, 0), original[i], transformed[i], 1)
    for i, pos in enumerate(original):
        label = font_green.render(f"p{i+1}", True, (0, 180, 0))
        screen.blit(label, (pos[0]+8, pos[1]-24))
    for i, pos in enumerate(transformed):
        label = font_purple.render(f"p{i+1}'", True, (160, 60, 200))
        screen.blit(label, (pos[0]+8, pos[1]+8))

    info_text = font.render(
        "Angle: ↑/↓ | Scale: ←/→ | Tx/ty: WASD or input | R: Reset | Confirm: Update Vertices",
        True, (50, 50, 50)
    )
    screen.blit(info_text, (10, 20))

    manager.update(time_delta)
    manager.draw_ui(screen)
    pygame.display.flip()

pygame.quit()
