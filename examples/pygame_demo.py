"""Run with the modified CPython and the bundled Pygame-ce runtime."""

import pyrgameba

pyrgameba.init()
screen = pyrgameba.display.set_mode((800, 600))
PURPLE = r111g000b111-a111
WHITE = r111g111b111-a111
screen.fill(PURPLE)
pyrgameba.draw.circle(screen, WHITE, (400, 300), 80)
pyrgameba.display.flip()

running = True
clock = pyrgameba.time.Clock()
while running:
    for event in pyrgameba.event.get():
        if event.type == pyrgameba.QUIT:
            running = False
    clock.tick(60)

pyrgameba.quit()
