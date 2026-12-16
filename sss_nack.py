"""sss-nack (Cozy Minimalist). Jalankan: tombol Run di VS Code (butuh: pip install pygame)
1 Pengaturan  2 Gambar  3 Ular  4 Makanan  5 Efek  6 Suara & skor  7 Mode  8 Game  9 Jalankan"""
# ===== 1. IMPORT & PENGATURAN =====
import array, json, math, os, random
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
import pygame

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

WIDTH, HEIGHT, FPS = 720, 620, 60
CELL, COLS, ROWS, TOP, CX = 24, 30, 22, 82, WIDTH // 2
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
WHITE, SAGE, SAGE_DARK = (255, 253, 250), (122, 168, 134), (96, 142, 108)
CORAL, HONEY, LAVENDER = (224, 122, 114), (232, 184, 96), (168, 146, 198)
SKY, APRICOT, BLUSH = (126, 168, 196), (228, 152, 112), (242, 164, 168)

KEYS = "name bg_top bg_bot card border shadow ink sub_ink grid_a grid_b".split()
THEMES = [dict(zip(KEYS, v)) for v in (
    ("Matcha Cream", (250, 246, 238), (242, 234, 222), (255, 253, 249), (226, 218, 206), (222, 213, 200),
     (74, 68, 64), (138, 130, 124), (232, 238, 224), (224, 232, 216)),
    ("Misty Sky", (238, 244, 248), (226, 236, 244), (252, 254, 255), (206, 220, 230), (200, 215, 226),
     (62, 74, 86), (124, 138, 152), (222, 234, 242), (214, 228, 238)),
    ("Cozy Dusk", (44, 42, 56), (36, 34, 46), (54, 52, 68), (76, 73, 94), (28, 26, 36),
     (236, 232, 226), (166, 160, 174), (52, 50, 66), (47, 45, 60)))]

FOLDER = os.path.dirname(os.path.abspath(__file__))
TITLE_FONT, BIG, MID, SMALL = (pygame.font.SysFont("trebuchetms,arial", s, bold=True) for s in (40, 32, 19, 14))


# ===== 2. FUNGSI BANTU GAMBAR =====
def draw_text(surf, text, font, color, pos):
    img = font.render(text, True, color)
    surf.blit(img, img.get_rect(center=pos))


def draw_card(surf, rect, fill, border, shadow, radius=18):
    rect = pygame.Rect(rect)
    pygame.draw.rect(surf, shadow, rect.move(0, 3), border_radius=radius)
    pygame.draw.rect(surf, fill, rect, border_radius=radius)
    pygame.draw.rect(surf, border, rect, 2, border_radius=radius)


def center_of(pos):
    return (pos[0] * CELL + CELL // 2, TOP + pos[1] * CELL + CELL // 2)

# ===== 3. ULAR (ENCAPSULATION) =====
class Snake:
    def __init__(self, speed=8.0):
        self.__body = deque((COLS // 2 - i, ROWS // 2) for i in range(3))
        self.__dir, self.__queue = RIGHT, deque()
        self.__grow, self.__base, self.__boost = 0, speed, 0.0

    def get_body(self): return list(self.__body)
    def get_head(self): return self.__body[0]
    def get_length(self): return len(self.__body)
    def get_speed(self): return min(20, self.__base * (1.6 if self.__boost > 0 else 1))
    def set_base_speed(self, value): self.__base = max(3, min(16, value))
    def grow(self, n=1): self.__grow += n
    def speed_up(self, seconds=5.0): self.__boost = seconds
    def tick(self, dt): self.__boost = max(0, self.__boost - dt)

    def shrink(self, n=1):
        for _ in range(min(n, len(self.__body) - 2)):
            self.__body.pop()

    def turn(self, new):
        last = self.__queue[-1] if self.__queue else self.__dir
        if new != last and new != (-last[0], -last[1]) and len(self.__queue) < 2:
            self.__queue.append(new)

    def move(self, wrap):                               # False = mati
        if self.__queue:
            self.__dir = self.__queue.popleft()
        x, y = self.__body[0][0] + self.__dir[0], self.__body[0][1] + self.__dir[1]
        if wrap:
            x, y = x % COLS, y % ROWS
        body = list(self.__body) if self.__grow else list(self.__body)[:-1]
        if not (0 <= x < COLS and 0 <= y < ROWS) or (x, y) in body:
            return False
        self.__body.appendleft((x, y))
        if self.__grow:
            self.__grow -= 1
        else:
            self.__body.pop()
        return True

    def draw(self, surf):
        for i, pos in reversed(list(enumerate(self.__body))):
            rect = pygame.Rect(0, 0, CELL - 2, CELL - 2)
            rect.center = center_of(pos)
            color = SAGE_DARK if i == 0 else SAGE if i % 2 == 0 else (144, 186, 154)
            pygame.draw.rect(surf, color, rect, border_radius=9)
            if self.__boost > 0:
                pygame.draw.rect(surf, HONEY, rect, 2, border_radius=9)
        hx, hy = center_of(self.__body[0])
        dx, dy = self.__dir
        for s in (-1, 1):                               # pipi & mata
            pygame.draw.circle(surf, BLUSH, (hx + dx, hy + s * 7) if dx else (hx + s * 7, hy + dy), 2)
            eye = (hx + dx * 4, hy + s * 4) if dx else (hx + s * 4, hy + dy * 4)
            pygame.draw.circle(surf, WHITE, eye, 4)
            pygame.draw.circle(surf, (64, 58, 56), eye, 2)


# ===== 4. MAKANAN (INHERITANCE + POLYMORPHISM) =====
class Food(ABC):
    NAME, DESC, COLOR, OUTLINE, TTL, SOUND = "", "", WHITE, WHITE, None, "eat"

    def __init__(self, pos):
        self.__pos, self.__ttl = pos, self.TTL

    def get_pos(self): return self.__pos

    def update(self, dt):
        if self.__ttl is None:
            return True
        self.__ttl -= dt
        return self.__ttl > 0

    @abstractmethod
    def apply_effect(self, snake): """Mengembalikan perubahan skor."""

    def draw_at(self, surf, center):
        r = 9 + round(math.sin(pygame.time.get_ticks() * 0.006))
        pygame.draw.circle(surf, self.OUTLINE, center, r + 2)
        pygame.draw.circle(surf, self.COLOR, center, r)
        pygame.draw.circle(surf, WHITE, (center[0] - 3, center[1] - 3), 2)


class NormalFood(Food):
    NAME, DESC, COLOR, OUTLINE = "Apel", "Apel: panjang +1, skor +10", CORAL, (176, 86, 80)

    def apply_effect(self, snake):
        snake.grow()
        return 10

    def draw_at(self, surf, center):
        super().draw_at(surf, center)
        pygame.draw.ellipse(surf, SAGE, (center[0], center[1] - 13, 6, 4))


class SpeedFood(Food):
    NAME, DESC, COLOR, OUTLINE = "Petir", "Petir: ngebut 5 detik, skor +25", HONEY, (186, 140, 62)
    TTL, SOUND = 8, "speed"

    def apply_effect(self, snake):
        snake.speed_up()
        return 25

    def draw_at(self, surf, center):
        super().draw_at(surf, center)
        x, y = center
        pygame.draw.lines(surf, WHITE, False, [(x + 2, y - 6), (x - 2, y), (x + 2, y), (x - 2, y + 6)], 2)


class PoisonFood(Food):
    NAME, DESC, COLOR, OUTLINE = "Racun", "Racun: ekor -2, skor -15", LAVENDER, (124, 102, 152)
    TTL, SOUND = 10, "poison"

    def apply_effect(self, snake):
        snake.shrink(2)
        return -15

    def draw_at(self, surf, center):
        super().draw_at(surf, center)
        x, y = center
        for d in (-3, 3):
            pygame.draw.line(surf, WHITE, (x - 3, y - d), (x + 3, y + d), 2)


FOODS = (NormalFood, SpeedFood, PoisonFood)

# ===== 5. EFEK VISUAL (INHERITANCE) =====
class Effect(ABC):
    def __init__(self, x, y, life):
        self._x, self._y, self._life = x, y, life

    def update(self):
        self._life -= 1
        return self._life > 0

    @abstractmethod
    def draw(self, surf): pass


class Particle(Effect):
    def __init__(self, x, y, color):
        super().__init__(x, y, 28)
        self.__color, self.__vx, self.__vy = color, random.uniform(-2.5, 2.5), random.uniform(-3.5, 1.5)

    def update(self):
        self._x, self._y, self.__vy = self._x + self.__vx, self._y + self.__vy, self.__vy + 0.12
        return super().update()

    def draw(self, surf):
        pygame.draw.circle(surf, self.__color, (int(self._x), int(self._y)), 3)


class FloatText(Effect):
    def __init__(self, x, y, text, color):
        super().__init__(x, y, 45)
        self.__text, self.__color = text, color

    def update(self):
        self._y -= 0.8
        return super().update()

    def draw(self, surf):
        draw_text(surf, self.__text, MID, self.__color, (self._x, self._y))


# ===== 6. SUARA, MUSIK & LEADERBOARD =====
class SoundManager:
    def __init__(self):
        self.enabled, self.music_on, self.__sounds, self.__music = True, True, {}, None
        try:
            rate = pygame.mixer.get_init()[0]
            n = int(rate * 0.08)
            for name, freqs in {"eat": (660, 880), "speed": (523, 784, 1047),
                                "poison": (300, 200), "die": (330, 262, 196)}.items():
                self.__sounds[name] = self.__make(
                    3200 * (1 - i / n) * math.sin(math.tau * f * i / rate) for f in freqs for i in range(n))
        except Exception:
            pass                                        # tanpa audio, game tetap jalan

    @staticmethod
    def __make(wave):
        channels = pygame.mixer.get_init()[2]
        data = array.array("h", (int(v) for v in wave for _ in range(channels)))
        return pygame.mixer.Sound(buffer=data.tobytes())

    def start_music(self):
        try:
            rate = pygame.mixer.get_init()[0]
            melody = [523, 659, 784, 659, 880, 784, 659, 587, 523, 659, 784, 1047, 880, 784, 587, 659,
                      698, 880, 1047, 880, 784, 659, 523, 659, 587, 698, 880, 698, 784, 587, 494, 587]
            bass = [131, 110, 131, 98, 175, 131, 147, 98]
            n = int(rate * 0.22)
            song = self.__make(
                min(1, i / 240) * (1 - i / n) * (1500 * math.sin(math.tau * f * i / rate)
                                                 + 1100 * math.sin(math.tau * bass[k // 4] * i / rate))
                for k, f in enumerate(melody) for i in range(n))
            pygame.mixer.set_reserved(1)
            self.__music = pygame.mixer.Channel(0)
            self.__music.play(song, loops=-1)
        except Exception:
            self.__music = None

    def toggle_music(self):
        self.music_on = not self.music_on
        if self.__music:
            self.__music.set_volume(1.0 if self.music_on else 0.0)

    def play(self, name):
        if self.enabled and name in self.__sounds:
            self.__sounds[name].play()


class LeaderboardManager:
    FILE = os.path.join(FOLDER, "snake_leaderboard.json")

    def __init__(self):
        try:
            with open(self.FILE) as f:
                self.__data = json.load(f)
        except (OSError, ValueError):
            self.__data = {}

    def get_scores(self, mode): return list(self.__data.get(mode, []))

    def add_score(self, mode, score):
        if score <= 0:
            return
        self.__data[mode] = sorted(self.get_scores(mode) + [score], reverse=True)[:5]
        try:
            with open(self.FILE, "w") as f:
                json.dump(self.__data, f)
        except OSError:
            pass

# ===== 7. MODE PERMAINAN =====
@dataclass(frozen=True)
class Mode:
    name: str
    wrap: bool
    speed: float


MODES = [Mode("Santai", True, 7), Mode("Klasik", False, 8), Mode("Ngebut", False, 11)]
MODE_RECTS = [pygame.Rect(60 + i * 206, 338, 188, 66) for i in range(3)]

# ===== 8. KONTROLER GAME =====
class Game:
    DIRS = {pygame.K_UP: UP, pygame.K_w: UP, pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
            pygame.K_LEFT: LEFT, pygame.K_a: LEFT, pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT}

    # 8.1 Persiapan
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("sss-nack")
        self.sound, self.board = SoundManager(), LeaderboardManager()
        self.state, self.mode_idx, self.theme_idx = "MENU", 1, 0
        self.sound.start_music()
        self.reset()

    def reset(self):
        self.mode = MODES[self.mode_idx]
        self.snake = Snake(self.mode.speed)
        self.foods, self.effects = [], []
        self.score, self.acc, self.timer, self.ready = 0, 0.0, 5.0, 1.5
        self.stats = {c.NAME: 0 for c in FOODS}
        self.reason = ""
        self.spawn(NormalFood)

    def start(self):
        self.reset()
        self.state = "PLAYING"

    # 8.2 Makanan
    def spawn(self, cls):
        taken = set(self.snake.get_body()) | {f.get_pos() for f in self.foods}
        hx, hy = self.snake.get_head()
        free = [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in taken and abs(x - hx) + abs(y - hy) >= 5]
        if free:
            self.foods.append(cls(random.choice(free)))

    def game_over(self, reason):
        self.sound.play("die")
        self.board.add_score(self.mode.name, self.score)
        self.reason, self.state = reason, "OVER"

    def eat(self, food):
        self.foods.remove(food)
        delta = food.apply_effect(self.snake)
        self.score = max(0, self.score + delta)
        self.stats[food.NAME] += 1
        x, y = center_of(food.get_pos())
        self.effects += [Particle(x, y, food.COLOR) for _ in range(8)]
        self.effects.append(FloatText(x, y, f"{delta:+d}", THEMES[self.theme_idx]["ink"]))
        self.sound.play(food.SOUND)
        self.snake.set_base_speed(self.mode.speed + (self.score // 100) * 0.6)
        if delta < 0 and self.score <= 0:               # skor habis karena racun = kalah (semua mode)
            self.game_over("Skor habis!")

    # 8.3 Input
    def key(self, k):
        if k == pygame.K_n:
            self.sound.enabled = not self.sound.enabled
        elif k == pygame.K_b:
            self.sound.toggle_music()
        elif k == pygame.K_t:
            self.theme_idx = (self.theme_idx + 1) % len(THEMES)
        elif self.state == "MENU":
            if k in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                self.mode_idx = (self.mode_idx + self.DIRS[k][0]) % 3
            elif k in (pygame.K_RETURN, pygame.K_SPACE):
                self.start()
        elif self.state == "PLAYING":
            if k in self.DIRS:
                self.snake.turn(self.DIRS[k])
            elif k in (pygame.K_p, pygame.K_ESCAPE):
                self.state = "PAUSED"
        elif k == pygame.K_m:
            self.state = "MENU"
        elif self.state == "PAUSED" and k in (pygame.K_p, pygame.K_ESCAPE):
            self.state, self.ready = "PLAYING", 1.5
        elif self.state == "OVER" and k == pygame.K_r:
            self.start()

    def click(self, pos):
        if self.state != "MENU":
            return
        for i, rect in enumerate(MODE_RECTS):
            if rect.collidepoint(pos):
                self.mode_idx = i
        if pygame.Rect(220, 464, 280, 52).collidepoint(pos):
            self.start()

    # 8.4 Logika tiap frame
    def update(self, dt):
        if self.state != "PAUSED":
            self.effects = [e for e in self.effects if e.update()]
        if self.state != "PLAYING":
            return
        if self.ready > 0:
            self.ready -= dt
            return
        self.snake.tick(dt)
        self.foods = [f for f in self.foods if f.update(dt)]
        self.timer -= dt
        if self.timer <= 0:
            self.timer = random.uniform(4, 8)
            if len(self.foods) < 3:
                self.spawn(random.choice(FOODS[1:]))
        self.acc += min(dt, 0.1)
        while self.state == "PLAYING" and self.acc >= 1 / self.snake.get_speed():
            self.acc -= 1 / self.snake.get_speed()
            if not self.snake.move(self.mode.wrap):
                self.game_over("Menabrak!")
                break
            for food in list(self.foods):
                if food.get_pos() == self.snake.get_head():
                    self.eat(food)
                    if self.state != "PLAYING":
                        break
            if self.state != "PLAYING":
                break
            if not any(isinstance(f, NormalFood) for f in self.foods):
                self.spawn(NormalFood)

    # 8.5 Menu
    def draw_menu(self):
        s, th = self.screen, THEMES[self.theme_idx]
        card = lambda rect, fill, border, radius: draw_card(s, rect, fill, border, th["shadow"], radius)
        draw_text(s, "sss-nack", TITLE_FONT, th["ink"], (CX, 62))
        draw_text(s, "edisi cozy minimalist", SMALL, th["sub_ink"], (CX, 96))
        card((120, 124, 480, 174), th["card"], th["border"], 20)
        for i, cls in enumerate(FOODS):
            cls((0, 0)).draw_at(s, (175, 158 + i * 52))
            draw_text(s, cls.DESC, MID, th["ink"], (CX + 28, 158 + i * 52))
        for i, (mode, rect, accent) in enumerate(zip(MODES, MODE_RECTS, (SAGE, APRICOT, CORAL))):
            sel = i == self.mode_idx
            card(rect, accent if sel else th["card"], accent if sel else th["border"], 16)
            draw_text(s, mode.name, MID, WHITE if sel else th["ink"], (rect.centerx, rect.y + 23))
            draw_text(s, "tembus dinding" if mode.wrap else "dinding batas", SMALL,
                      WHITE if sel else th["sub_ink"], (rect.centerx, rect.y + 46))
        name = MODES[self.mode_idx].name
        top = ", ".join(map(str, self.board.get_scores(name))) or "belum ada rekor"
        draw_text(s, f"Top 5 ({name}): {top}", SMALL, th["sub_ink"], (CX, 434))
        card((220, 464, 280, 50), SAGE, SAGE_DARK, 25)
        draw_text(s, "Mulai Bermain  [Enter]", MID, WHITE, (CX, 489))
        bgm, sfx = ("on" if v else "off" for v in (self.sound.music_on, self.sound.enabled))
        draw_text(s, f"[T] Tema: {th['name']}   •   [B] Musik: {bgm}   •   [N] Suara: {sfx}",
                  SMALL, th["ink"], (CX, 546))
        draw_text(s, "Panah / WASD: gerak   •   P: jeda", SMALL, th["sub_ink"], (CX, 574))

    # 8.6 Layar permainan
    def draw(self):
        s, th = self.screen, THEMES[self.theme_idx]
        for y in range(0, HEIGHT, 4):                   # latar gradasi
            color = [a + (b - a) * y // HEIGHT for a, b in zip(th["bg_top"], th["bg_bot"])]
            pygame.draw.rect(s, color, (0, y, WIDTH, 4))
        if self.state == "MENU":
            return self.draw_menu()
        for x in range(COLS):
            for y in range(ROWS):
                pygame.draw.rect(s, th["grid_b" if (x + y) % 2 else "grid_a"],
                                 (x * CELL, TOP + y * CELL, CELL, CELL))
        pygame.draw.rect(s, SKY if self.mode.wrap else CORAL, (0, TOP, COLS * CELL, ROWS * CELL), 3)
        for f in self.foods:
            f.draw_at(s, center_of(f.get_pos()))
        self.snake.draw(s)
        for e in self.effects:
            e.draw(s)
        best = max([self.score] + self.board.get_scores(self.mode.name)[:1])
        labels = (f"Skor: {self.score}", f"Best: {best}", f"Panjang: {self.snake.get_length()}", self.mode.name)
        for i, (label, accent) in enumerate(zip(labels, (APRICOT, HONEY, SAGE, SKY))):
            draw_card(s, (14 + i * 176, 16, 164, 46), th["card"], accent, th["shadow"], 14)
            draw_text(s, label, MID, th["ink"], (96 + i * 176, 39))
        if self.state == "PLAYING" and self.ready > 0:
            draw_card(s, (CX - 42, 230, 84, 72), th["card"], SAGE, th["shadow"], 20)
            draw_text(s, str(math.ceil(self.ready / 0.5)), BIG, th["ink"], (CX, 266))
        if self.state in ("PAUSED", "OVER"):
            over = self.state == "OVER"
            accent = CORAL if over else SKY
            draw_card(s, (120, 225, 480, 195), th["card"], accent, th["shadow"], 22)
            draw_text(s, "Permainan Selesai" if over else "Permainan Dijeda", BIG, accent, (CX, 270))
            if over and self.reason:
                draw_text(s, self.reason, SMALL, th["sub_ink"], (CX, 298))
            draw_text(s, "   •   ".join(f"{k}: {v}" for k, v in self.stats.items()), MID, th["ink"], (CX, 326))
            draw_text(s, "[R] Main Lagi   •   [M] Menu Utama" if over else "[P] Lanjut   •   [M] Menu Utama",
                      MID, SAGE_DARK, (CX, 380))

    # 8.7 Loop utama
    def run(self):
        clock, running = pygame.time.Clock(), True
        while running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.KEYDOWN:
                    self.key(e.key)
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    self.click(e.pos)
                elif e.type == pygame.WINDOWFOCUSLOST and self.state == "PLAYING":
                    self.state = "PAUSED"
            self.update(clock.tick(FPS) / 1000)
            self.draw()
            pygame.display.flip()
        pygame.quit()


# ===== 9. MENJALANKAN PROGRAM =====
if __name__ == "__main__":
    Game().run()