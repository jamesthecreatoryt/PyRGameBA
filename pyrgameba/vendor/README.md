# Vendored Pygame-ce

This directory contains an unmodified source checkout of Pygame Community
Edition 2.5.8, pinned to commit `c8200a9eaa530f884a0a4c3384cefc48006e58be`.
PyRGameBA's custom pixel storage is implemented in `pyrgameba/framebuffer.py`
as a software framebuffer, then converted to SDL's supported RGBA format at
presentation. SDL and Windows display modes are not assumed to support the
custom bit layout directly. Upstream source and license files are retained
under `pygame-ce/`; fork-specific changes should be isolated and recorded here.
