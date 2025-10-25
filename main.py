# slide_31/main.py
import pygame
import random
import time

# ----------------
# 基本設定
# ----------------
WIDTH, HEIGHT = 480, 600
BOARD_SIZE = 4
TILE_GAP = 6
MARGIN = 24
INFO_H = 110

# 淡いピンク系
BG_COLOR = (255, 245, 248)
BOARD_BG = (255, 230, 240)
TILE_COLOR = (255, 210, 225)
TILE_COLOR_ALT = (255, 220, 235)
EMPTY_COLOR = (255, 245, 248)
TEXT_COLOR = (90, 60, 70)
ACCENT = (255, 130, 170)

FPS = 60

pygame.init()
pygame.display.set_caption("Slide Puzzle 4x4")
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

def jp_font(size):
    path = pygame.font.match_font('meiryo,ms gothic,arial unicode ms')
    return pygame.font.Font(path, size)

# 小さめフォント
FONT = jp_font(18)
BIG = jp_font(28)

# ----------------
# 盤面ユーティリティ
# ----------------
def goal_board(n):
    return list(range(1, n*n)) + [0]

def inversions(seq):
    nums = [x for x in seq if x != 0]
    inv = 0
    for i in range(len(nums)):
        for j in range(i+1, len(nums)):
            if nums[i] > nums[j]:
                inv += 1
    return inv

def blank_row_from_bottom(seq, n):
    idx = seq.index(0)
    row = idx // n
    return n - row

def is_solvable(seq, n):
    inv = inversions(seq)
    blank_from_bottom = blank_row_from_bottom(seq, n)
    if n % 2 == 1:
        return inv % 2 == 0
    else:
        return (blank_from_bottom % 2 == 1 and inv % 2 == 0) or \
               (blank_from_bottom % 2 == 0 and inv % 2 == 1)

def shuffled_solvable(n):
    goal = goal_board(n)
    while True:
        cand = goal[:]
        random.shuffle(cand)
        if cand != goal and is_solvable(cand, n):
            return cand

def index_to_rc(i, n):
    return i // n, i % n

def rc_to_index(r, c, n):
    return r * n + c

# ----------------
# ゲーム状態
# ----------------
class Game:
    def __init__(self, n=BOARD_SIZE):
        self.n = n
        self.board = shuffled_solvable(n)
        self.moves = 0
        self.start_time = time.time()
        self.finished = False

        board_side = WIDTH - MARGIN*2
        self.cell = (board_side - TILE_GAP*(n-1)) // n
        self.board_rect = pygame.Rect(MARGIN, INFO_H + MARGIN, board_side, board_side)

    def time_sec(self):
        if self.finished:
            return int(self.end_time - self.start_time)
        return int(time.time() - self.start_time)

    def is_goal(self):
        return self.board == goal_board(self.n)

    def find_blank_rc(self):
        idx = self.board.index(0)
        return index_to_rc(idx, self.n)

    def can_move(self, r, c):
        br, bc = self.find_blank_rc()
        return (abs(br - r) + abs(bc - c)) == 1

    def move_rc(self, r, c):
        if not self.can_move(r, c):
            return False
        br, bc = self.find_blank_rc()
        bi = rc_to_index(br, bc, self.n)
        ti = rc_to_index(r, c, self.n)
        self.board[bi], self.board[ti] = self.board[ti], self.board[bi]
        self.moves += 1
        if self.is_goal():
            self.finished = True
            self.end_time = time.time()
        return True

    def move_key(self, key):
        br, bc = self.find_blank_rc()
        tr, tc = br, bc
        if key == pygame.K_UP:
            tr = br + 1
        elif key == pygame.K_DOWN:
            tr = br - 1
        elif key == pygame.K_LEFT:
            tc = bc + 1
        elif key == pygame.K_RIGHT:
            tc = bc - 1
        else:
            return False
        if 0 <= tr < self.n and 0 <= tc < self.n:
            return self.move_rc(tr, tc)
        return False

    def rc_from_mouse(self, mx, my):
        if not self.board_rect.collidepoint(mx, my):
            return None
        x0, y0 = self.board_rect.topleft
        relx, rely = mx - x0, my - y0
        stride = self.cell + TILE_GAP
        c = relx // stride
        r = rely // stride
        if r < 0 or c < 0 or r >= self.n or c >= self.n:
            return None
        cx = int(c) * stride
        cy = int(r) * stride
        if not (cx <= relx <= cx + self.cell and cy <= rely <= cy + self.cell):
            return None
        return int(r), int(c)

    def reset(self):
        self.board = shuffled_solvable(self.n)
        self.moves = 0
        self.start_time = time.time()
        self.finished = False

# ----------------
# 描画
# ----------------
def draw(game: Game):
    screen.fill(BG_COLOR)

    # クリア前：タイトルと情報行を表示
    if not game.finished:
        title = BIG.render("Slide Puzzle 4x4", True, ACCENT)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 16))

        info_text = FONT.render(
            f"Moves: {game.moves}   Time: {game.time_sec()}s   R: Restart  Esc: Exit",
            True, TEXT_COLOR
        )
        screen.blit(info_text, (WIDTH//2 - info_text.get_width()//2, 60))

    # 盤面背景
    pygame.draw.rect(screen, BOARD_BG, game.board_rect, border_radius=18)

    # タイル描画
    stride = game.cell + TILE_GAP
    for i, v in enumerate(game.board):
        r, c = index_to_rc(i, game.n)
        x = game.board_rect.left + c * stride
        y = game.board_rect.top + r * stride
        rect = pygame.Rect(x, y, game.cell, game.cell)

        if v == 0:
            pygame.draw.rect(screen, EMPTY_COLOR, rect, border_radius=14)
            continue

        base = TILE_COLOR if (r + c) % 2 == 0 else TILE_COLOR_ALT
        pygame.draw.rect(screen, base, rect, border_radius=14)
        pygame.draw.rect(screen, (255, 255, 255), rect.inflate(-4, -4), width=2, border_radius=12)

        label = FONT.render(str(v), True, TEXT_COLOR)
        screen.blit(label, (rect.centerx - label.get_width() // 2,
                            rect.centery - label.get_height() // 2))

    # クリア時はタイトルも情報行も出さず、専用のリザルトだけ表示
    if game.finished:
        msg = BIG.render("Completed!", True, ACCENT)
        res = FONT.render(f"Moves: {game.moves}   Time: {game.time_sec()}s", True, TEXT_COLOR)
        sub = FONT.render("Rでリスタートできます / Escで終了", True, TEXT_COLOR)

        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, 20))
        screen.blit(res, (WIDTH//2 - res.get_width()//2, 56))
        screen.blit(sub, (WIDTH//2 - sub.get_width()//2, 80))

    pygame.display.flip()

# ----------------
# メイン
# ----------------
def main():
    game = Game()
    running = True
    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    game.reset()
                elif event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    game.move_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = game.rc_from_mouse(*event.pos)
                if pos is not None:
                    r, c = pos
                    game.move_rc(r, c)
        draw(game)
    pygame.quit()

if __name__ == "__main__":
    main()
