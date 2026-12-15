import pygame
from config import *


def font(size, bold=False):
    return pygame.font.SysFont("segoeui", size, bold=bold)


def draw_text(surface, text, pos, size=22, color=WHITE, bold=False,
              max_width=None, center=False):
    rendered = font(size, bold).render(str(text), True, color)
    if max_width and rendered.get_width() > max_width:
        words = str(text).split()
        lines = []
        current = ""
        for word in words:
            test = (current + " " + word).strip()
            if font(size, bold).render(test, True, color).get_width() <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        y = pos[1]
        for line in lines:
            draw_text(surface, line, (pos[0], y), size, color, bold,
                      center=center)
            y += size + 5
        return
    rect = rendered.get_rect(center=pos) if center else rendered.get_rect(topleft=pos)
    surface.blit(rendered, rect)


def load_image(relative_path, size=None):
    if not relative_path:
        return None
    path = ASSETS / relative_path
    try:
        image = pygame.image.load(str(path)).convert_alpha()
        if size:
            image = pygame.transform.smoothscale(image, size)
        return image
    except (pygame.error, FileNotFoundError):
        return None


def draw_evidence_icon(surface, rect, icon="clue", color=GOLD):
    rect = pygame.Rect(rect)
    center = rect.center
    scale = max(1, min(rect.width, rect.height))
    line = max(2, scale // 16)
    radius = max(6, scale // 4)

    if icon in ("clock", "gear"):
        pygame.draw.circle(surface, color, center, radius, line)
        pygame.draw.line(surface, color, center,
                         (center[0], center[1] - radius // 2), line)
        pygame.draw.line(surface, color, center,
                         (center[0] + radius // 2, center[1]), line)
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            start = (center[0] + dx * (radius - line), center[1] + dy * (radius - line))
            end = (center[0] + dx * (radius + line * 2), center[1] + dy * (radius + line * 2))
            pygame.draw.line(surface, color, start, end, line)
    elif icon in ("leaf", "plant", "orchid"):
        leaf = pygame.Rect(0, 0, radius * 2, radius)
        leaf.center = (center[0], center[1] - line)
        pygame.draw.ellipse(surface, color, leaf, line)
        pygame.draw.line(surface, color, (center[0], leaf.top),
                         (center[0], rect.bottom - line), line)
        pygame.draw.line(surface, color, center,
                         (center[0] + radius // 2, center[1] - radius // 2), line)
    elif icon in ("vial", "bottle", "sample"):
        neck = pygame.Rect(center[0] - radius // 3, center[1] - radius,
                           2 * radius // 3, radius // 2)
        body = pygame.Rect(center[0] - radius // 2, center[1] - radius // 2,
                           radius, radius + line)
        pygame.draw.rect(surface, color, neck, line)
        pygame.draw.rect(surface, color, body, line, border_radius=line)
        pygame.draw.line(surface, color, (body.left + line, center[1]),
                         (body.right - line, center[1]), line)
    elif icon in ("document", "log", "chart", "sheet", "receipt"):
        paper = pygame.Rect(0, 0, radius * 2, radius * 2 + line)
        paper.center = center
        pygame.draw.rect(surface, color, paper, line, border_radius=line)
        for offset in (-radius // 2, 0, radius // 2):
            pygame.draw.line(surface, color,
                             (paper.left + line * 2, center[1] + offset),
                             (paper.right - line * 2, center[1] + offset), line)
    elif icon in ("footprints", "tracks", "dust"):
        for offset, direction in ((-radius // 2, -1), (radius // 2, 1)):
            foot = pygame.Rect(0, 0, radius // 2 + line, radius + line)
            foot.center = (center[0] + offset, center[1] + direction * radius // 3)
            pygame.draw.ellipse(surface, color, foot)
            toe = (foot.centerx + line, foot.top + line)
            pygame.draw.circle(surface, color, toe, max(2, line))
    elif icon in ("key", "token", "badge"):
        pygame.draw.circle(surface, color, (center[0] - radius // 2, center[1]), radius // 3, line)
        pygame.draw.line(surface, color, (center[0] - radius // 4, center[1]),
                         (center[0] + radius, center[1]), line)
        pygame.draw.line(surface, color, (center[0] + radius // 2, center[1]),
                         (center[0] + radius // 2, center[1] + radius // 3), line)
        pygame.draw.line(surface, color, (center[0] + radius, center[1]),
                         (center[0] + radius, center[1] + radius // 3), line)
    elif icon in ("camera", "cctv", "lens", "telescope"):
        body = pygame.Rect(center[0] - radius, center[1] - radius // 2,
                           radius * 2, radius)
        pygame.draw.rect(surface, color, body, line, border_radius=line * 2)
        pygame.draw.circle(surface, color, center, radius // 3, line)
        if icon in ("telescope", "lens"):
            pygame.draw.line(surface, color, (body.left, body.bottom),
                             (body.left - radius // 2, body.bottom + radius), line)
    elif icon in ("microphone", "audio", "signal", "radio"):
        capsule = pygame.Rect(center[0] - radius // 3, center[1] - radius,
                              2 * radius // 3, radius * 2)
        pygame.draw.ellipse(surface, color, capsule, line)
        pygame.draw.arc(surface, color,
                        pygame.Rect(center[0] - radius, center[1] - radius // 2,
                                    radius * 2, radius * 2), 0, 3.14, line)
        pygame.draw.line(surface, color, center,
                         (center[0], rect.bottom - line), line)
        pygame.draw.line(surface, color,
                         (center[0] - radius // 2, rect.bottom - line),
                         (center[0] + radius // 2, rect.bottom - line), line)
    elif icon in ("star", "scope", "light"):
        points = []
        for i in range(10):
            angle = -1.5708 + i * 0.6283
            point_radius = radius if i % 2 == 0 else radius // 2
            points.append((center[0] + int(point_radius * pygame.math.Vector2(1, 0).rotate_rad(angle).x),
                           center[1] + int(point_radius * pygame.math.Vector2(1, 0).rotate_rad(angle).y)))
        pygame.draw.polygon(surface, color, points, line)
    else:
        pygame.draw.circle(surface, color, center, radius, line)
        pygame.draw.circle(surface, color, center, max(2, line), 0)


def draw_avatar(surface, rect, name, accent=GOLD):
    rect = pygame.Rect(rect)
    center_x = rect.centerx
    head_radius = max(7, min(rect.width, rect.height) // 6)
    head_center = (center_x, rect.y + rect.height // 3)
    pygame.draw.circle(surface, accent, head_center, head_radius)
    shoulders = pygame.Rect(0, 0, int(rect.width * 0.62), int(rect.height * 0.38))
    shoulders.midtop = (center_x, head_center[1] + head_radius // 2)
    pygame.draw.ellipse(surface, accent, shoulders)
    initials = "".join(part[0] for part in str(name).split()[:2]).upper()
    text = font(max(12, head_radius), True).render(initials, True, NAVY)
    surface.blit(text, text.get_rect(center=head_center))


def safe_play_sound(app, name):
    path = ASSETS / "sound" / name
    try:
        app.sounds[name].play()
    except (KeyError, AttributeError, pygame.error):
        pass


class Button:
    def __init__(self, rect, text, action=None, image=None, color=PANEL_LIGHT,
                 text_color=WHITE, font_size=22):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.action = action
        self.image = image
        self.color = color
        self.text_color = text_color
        self.font_size = font_size
        self.hovered = False
        self.enabled = True

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.enabled and self.rect.collidepoint(event.pos)
        if not self.enabled:
            return None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return self.action
        return None

    def draw(self, surface):
        shadow = self.rect.move(0, 3)
        if self.enabled:
            pygame.draw.rect(surface, BLACK, shadow, border_radius=10)
        color = (
            tuple(min(255, channel + 22) for channel in self.color)
            if self.hovered else self.color if self.enabled else PANEL
        )
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        if self.image:
            image = pygame.transform.smoothscale(self.image, self.rect.size)
            surface.blit(image, self.rect)
        else:
            size = self.font_size
            while (
                size > 10
                and font(size, True).size(self.text)[0] > self.rect.width - 20
            ):
                size -= 1
            draw_text(surface, self.text, self.rect.center,
                      size, self.text_color if self.enabled else MUTED,
                      True, center=True)
        border = GOLD if self.hovered else PANEL_LIGHT if self.enabled else PANEL
        pygame.draw.rect(surface, border, self.rect, 2, border_radius=10)


class ScrollPanel:
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)

    def draw(self, surface, title, lines):
        pygame.draw.rect(surface, PANEL, self.rect, border_radius=10)
        pygame.draw.rect(surface, GOLD, self.rect, 2, border_radius=10)
        draw_text(surface, title, (self.rect.x + 18, self.rect.y + 14), 25, GOLD, True)
        y = self.rect.y + 52
        for line in lines:
            draw_text(surface, line, (self.rect.x + 18, y), 17,
                      WHITE, False, max_width=self.rect.width - 36)
            y += 24
