"""Color Garden: collect the moving color orbs with WASD or arrow keys.

Run with the merged RGBA interpreter:
    python color_garden.py
"""

import random
import pyrgameba


WIDTH, HEIGHT = 800, 600
PLAYER_SPEED = 5
ORB_RADIUS = 15

# Every color below is a native 3-bit-per-channel CPython literal.
INK = r000g000b001-a111
NAVY = r000g001b011-a111
BLUE = r001g011b111-a111
CYAN = r000g111b111-a111
MINT = r001g111b101-a111
GREEN = r001g111b001-a111
LIME = r101g111b000-a111
YELLOW = r111g111b000-a111
GOLD = r111g101b000-a111
ORANGE = r111g011b000-a111
CORAL = r111g011b011-a111
RED = r111g000b001-a111
PINK = r111g001b101-a111
MAGENTA = r111g000b111-a111
VIOLET = r101g001b111-a111
WHITE = r111g111b111-a111

SKY = (CYAN, BLUE, VIOLET, MAGENTA, PINK, CORAL, ORANGE, GOLD,
       YELLOW, LIME, GREEN, MINT)
ORB_COLORS = (RED, ORANGE, GOLD, YELLOW, LIME, GREEN, MINT, CYAN,
              BLUE, VIOLET, MAGENTA, PINK, WHITE)


def new_orb():
    return (random.randint(ORB_RADIUS, WIDTH - ORB_RADIUS),
            random.randint(ORB_RADIUS, HEIGHT - ORB_RADIUS),
            random.choice(ORB_COLORS))


def main():
    pyrgameba.init()
    screen = pyrgameba.display.set_mode((WIDTH, HEIGHT))
    pyrgameba.display.set_caption("Color Garden — collect the glowing orbs!")
    clock = pyrgameba.time.Clock()

    # Build the checkerboard once; the background never changes.
    background = pyrgameba.Surface16((WIDTH, HEIGHT))
    background.fill(INK)
    tile = 50
    for row, y in enumerate(range(0, HEIGHT, tile)):
        for col, x in enumerate(range(0, WIDTH, tile)):
            pyrgameba.draw.rect(background, SKY[(row + col) % len(SKY)],
                                (x, y, tile - 2, tile - 2))

    player_x, player_y = WIDTH // 2, HEIGHT // 2
    player_color = WHITE
    orbs = [new_orb() for _ in range(9)]
    score = 0
    running = True

    while running:
        for event in pyrgameba.event.get():
            if event.type == pyrgameba.QUIT:
                running = False
            elif event.type == pyrgameba.KEYDOWN and event.key == pyrgameba.K_ESCAPE:
                running = False

        keys = pyrgameba.key.get_pressed()
        dx = int(keys[pyrgameba.K_RIGHT] or keys[pyrgameba.K_d]) - int(
            keys[pyrgameba.K_LEFT] or keys[pyrgameba.K_a])
        dy = int(keys[pyrgameba.K_DOWN] or keys[pyrgameba.K_s]) - int(
            keys[pyrgameba.K_UP] or keys[pyrgameba.K_w])
        player_x = max(18, min(WIDTH - 18, player_x + dx * PLAYER_SPEED))
        player_y = max(18, min(HEIGHT - 18, player_y + dy * PLAYER_SPEED))

        for i, (orb_x, orb_y, orb_color) in enumerate(orbs):
            if (player_x - orb_x) ** 2 + (player_y - orb_y) ** 2 < 32 ** 2:
                score += 1
                player_color = orb_color
                orbs[i] = new_orb()

        screen.blit(background, (0, 0))

        # Colorful collectible orbs, each using a different RGBA literal.
        for orb_x, orb_y, orb_color in orbs:
            pyrgameba.draw.circle(screen, orb_color, (orb_x, orb_y), ORB_RADIUS)
            pyrgameba.draw.circle(screen, WHITE, (orb_x - 4, orb_y - 5), 4)

        # The player's color changes to the last orb collected.
        pyrgameba.draw.circle(screen, INK, (player_x, player_y), 20)
        pyrgameba.draw.circle(screen, player_color, (player_x, player_y), 16)
        pyrgameba.draw.circle(screen, WHITE, (player_x - 5, player_y - 6), 4)

        pyrgameba.display.flip()
        clock.tick(30)

    pyrgameba.quit()


if __name__ == "__main__":
    main()
