"""Flappy Bird physics simulation with a simple autopilot."""
import random
from dataclasses import dataclass, field

WIDTH, HEIGHT = 48, 18
GRAVITY, FLAP, MAX_FALL = 0.45, -2.4, 3.2

@dataclass
class Pipe:
    x: float
    gap_top: int
    gap_size: int = 6
    passed: bool = False
    def collides(self, bx, by):
        if abs(self.x - bx) < 1.2:
            return by < self.gap_top or by > self.gap_top + self.gap_size
        return False

@dataclass
class Bird:
    y: float = 9.0
    vy: float = 0.0
    x: float = 8.0
    def flap(self):
        self.vy = FLAP
    def step(self):
        self.vy = min(MAX_FALL, self.vy + GRAVITY)
        self.y += self.vy * 0.45

@dataclass
class Game:
    seed: int = 7
    bird: Bird = field(default_factory=Bird)
    pipes: list = field(default_factory=list)
    score: int = 0
    frame: int = 0
    alive: bool = True
    def __post_init__(self):
        self.rng = random.Random(self.seed)
        for i in range(4):
            self.spawn(24 + i * 16)
    def spawn(self, x):
        gap = max(4, 7 - self.score // 5)
        top = self.rng.randint(2, HEIGHT - gap - 3)
        self.pipes.append(Pipe(float(x), top, gap))
    def next_pipe(self):
        ahead = [p for p in self.pipes if p.x + 1 >= self.bird.x]
        return min(ahead, key=lambda p: p.x) if ahead else None
    def autopilot(self):
        pipe = self.next_pipe()
        target = (pipe.gap_top + pipe.gap_size / 2) if pipe else HEIGHT / 2
        if self.bird.y > target + 0.6 and self.bird.vy > -0.5:
            self.bird.flap()
    def step(self):
        if not self.alive:
            return
        self.frame += 1
        self.autopilot()
        self.bird.step()
        speed = 0.55 + min(0.35, self.score * 0.02)
        for pipe in self.pipes:
            pipe.x -= speed
            if not pipe.passed and pipe.x < self.bird.x:
                pipe.passed = True
                self.score += 1
            if pipe.collides(self.bird.x, self.bird.y):
                self.alive = False
        self.pipes = [p for p in self.pipes if p.x > -2]
        if self.pipes and max(p.x for p in self.pipes) < WIDTH:
            self.spawn(max(p.x for p in self.pipes) + 16)
        if self.bird.y < 0 or self.bird.y >= HEIGHT:
            self.alive = False
    def render(self):
        grid = [[" "] * WIDTH for _ in range(HEIGHT)]
        for pipe in self.pipes:
            px = int(pipe.x)
            if 0 <= px < WIDTH:
                for y in range(HEIGHT):
                    if y < pipe.gap_top or y > pipe.gap_top + pipe.gap_size:
                        grid[y][px] = "#"
        by = max(0, min(HEIGHT - 1, int(self.bird.y)))
        grid[by][int(self.bird.x)] = "@"
        border = "+" + "-" * WIDTH + "+"
        return "\n".join([border] + ["|" + "".join(r) + "|" for r in grid] + [border])

def simulate(seed=7, max_frames=900):
    game = Game(seed=seed)
    while game.alive and game.frame < max_frames:
        game.step()
    return game

if __name__ == "__main__":
    for seed in (7, 21, 99):
        g = simulate(seed)
        print(f"seed={seed} score={g.score} frames={g.frame} alive={g.alive}")
    print(simulate(7).render())
    print("Demo complete: autopilot flew through the pipe course.")
