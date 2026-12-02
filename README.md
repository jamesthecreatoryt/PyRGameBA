# PyRGameBA customized Pygame-ce distribution

PyRGameBA contains the Pygame-ce 2.5.8 source under
`pyrgameba/vendor/pygame-ce` and
adds a compact software framebuffer for the project's custom color format.
The existing Pygame-ce source and its license notices are retained. The
custom framebuffer is isolated in `pyrgameba/framebuffer.py`.

## Pixel format

The CPython literal remains a 12-bit packed integer:

```text
RRR GGG BBB AAA
```

PyRGameBA stores each pixel as a 16-bit word:

```text
RRR GGG BBB AAA 0000
```

So `r111g000b111-a111` is still `0xE3F` in CPython, and its framebuffer
storage word is `0xE3F0`. The final four bits are always zero. This format is
neither RGB565 nor RGBA4444. Each of the 4096 colors has a precomputed storage
word and an 8-bit RGBA presentation tuple.

SDL and Windows display modes are not assumed to support this custom 16-bit
layout. PyRGameBA keeps exact 16-bit storage words for pixel reads and uses a
normal SDL RGBA surface for fast drawing and display. SDL handles conversion
and alpha compositing when that surface is presented. When code asks for the
16-bit buffer after drawing, PyRGameBA quantizes the rendered pixels back into
the custom storage format.

## Quick start

Run using the modified CPython that recognizes the color literal:

```python
import pyrgameba

pyrgameba.init()
screen = pyrgameba.display.set_mode((800, 600))
PURPLE = r111g000b111-a111
screen.fill(PURPLE)
pyrgameba.display.flip()
```

The high-level `pyrgameba.display`, `pyrgameba.draw`, `init`, and `quit` API
works with the custom framebuffer. Other Pygame modules are forwarded from the
installed Pygame-ce runtime where practical, such as `pyrgameba.event` and
`pyrgameba.font`. Pygame-ce must be installed to run the display adapter.

With standard Python, use the equivalent integer because that interpreter
does not recognize the custom literal:

```python
import pyrgameba

PURPLE = 0xE3F
pyrgameba.init()
screen = pyrgameba.display.set_mode((800, 600))
screen.fill(PURPLE)
pyrgameba.display.flip()
```

The original conversion API remains available: `pyrgameba.color(value)`
returns a conventional 8-bit RGBA tuple, and `to_storage16(value)` returns the
custom 16-bit word. `Surface16.get_storage_at((x, y))` reads the exact stored
word. `pyrgameba.draw.rect` and `pyrgameba.draw.circle` write directly to the
custom framebuffer.

## Source bundle and licensing

The source copy is pinned to Pygame-ce 2.5.8 commit
`c8200a9eaa530f884a0a4c3384cefc48006e58be`. See
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and the upstream license
files under `pyrgameba/vendor/pygame-ce/docs/` before redistributing a built bundle.
PyRGameBA does not overwrite or modify the separately installed Pygame.

The vendored source is included in source archives and wheels through
`MANIFEST.in` and package-data settings.
Building a native Pygame wheel from source still requires the build tools and
SDL dependencies listed in the upstream Pygame-ce documentation; this project
does not claim that its Python framebuffer changes add a new SDL native pixel
format.

## Tests and example

Run `python -m unittest discover -s tests -v`. The tests cover validation,
alpha, the `0xE3F -> 0xE3F0` conversion, all 4096 colors, and display
presentation. Run `python examples/pygame_demo.py` under modified CPython for
the literal-based example.
