#!/usr/bin/python3
"""Render two color patterns in a private, short-lived X11 test window."""
import ctypes as C
import os
import sys
import time

I, U, L, P, F = C.c_int, C.c_uint, C.c_ulong, C.c_void_p, C.c_float
X = C.CDLL("libX11.so.6")
GL = C.CDLL("libGL.so.1")


def fn(lib, name, result, *args):
    value = getattr(lib, name)
    value.restype = result
    value.argtypes = args
    return value


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


class VisualInfo(C.Structure):
    _fields_ = [("visual", P), ("id", L), ("screen", I), ("depth", I),
                ("vclass", I), ("r", L), ("g", L), ("b", L), ("entries", I), ("bits", I)]


class Attributes(C.Structure):
    _fields_ = [(n, L) for n in ("background_pixmap", "background_pixel",
                                  "border_pixmap", "border_pixel")]
    _fields_ += [(n, I) for n in ("bit_gravity", "win_gravity", "backing_store")]
    _fields_ += [("planes", L), ("pixel", L), ("save_under", I),
                 ("events", L), ("exclude", L), ("override_redirect", I),
                 ("colormap", L), ("cursor", L)]


d = fn(X, "XOpenDisplay", P, C.c_char_p)(None)
require(d, "Desktop unavailable. Start the mi9 desktop first.")
screen = fn(X, "XDefaultScreen", I, P)(d)
root = fn(X, "XRootWindow", L, P, I)(d, screen)
attr = (I * 9)(4, 5, 8, 8, 9, 8, 10, 8, 0)
vi = fn(GL, "glXChooseVisual", C.POINTER(VisualInfo), P, I, P)(d, screen, attr)
require(vi, "No suitable RGB visual")
v = vi.contents
require((v.r, v.g, v.b) == (0xff0000, 0xff00, 0xff), "Unsupported window masks")
a = Attributes()
a.override_redirect = 1
a.colormap = fn(X, "XCreateColormap", L, P, L, P, I)(d, root, v.visual, 0)
width, height = 224, 144
win = fn(X, "XCreateWindow", L, P, L, I, I, U, U, U, I, U, P, L, P)(
    d, root, 52, 74, width, height, 0, v.depth, 1, v.visual,
    (1 << 3) | (1 << 9) | (1 << 13), C.byref(a))
fn(X, "XStoreName", I, P, L, C.c_char_p)(d, win, b"Mi9 GPU test")
fn(X, "XMapRaised", I, P, L)(d, win)
sync = fn(X, "XSync", I, P, I)
sync(d, 0)
ctx = fn(GL, "glXCreateContext", P, P, P, P, I)(d, vi, None, 1)
require(ctx, "GLX context creation failed")
make = fn(GL, "glXMakeCurrent", I, P, L, P)
require(make(d, win, ctx), "Cannot bind GLX context")
renderer = fn(GL, "glGetString", C.c_char_p, U)(0x1f01).decode()
print("Renderer:", renderer, flush=True)
kgsl = False
for name in os.listdir("/proc/self/fd"):
    try:
        if os.readlink("/proc/self/fd/" + name) == "/dev/kgsl-3d0":
            kgsl = True
            break
    except OSError:
        pass
require(kgsl and "Adreno" in renderer and "640" in renderer, "Adreno/KGSL not confirmed")
print("KGSL: open")
fn(GL, "glViewport", None, I, I, I, I)(0, 0, width, height)
begin = fn(GL, "glBegin", None, U)
end = fn(GL, "glEnd", None)
color = fn(GL, "glColor3ub", None, C.c_ubyte, C.c_ubyte, C.c_ubyte)
vertex = fn(GL, "glVertex2f", None, F, F)
clear_color = fn(GL, "glClearColor", None, F, F, F, F)
clear = fn(GL, "glClear", None, U)
read = fn(GL, "glReadPixels", None, I, I, I, I, U, U, P)
swap = fn(GL, "glXSwapBuffers", None, P, L)
finish = fn(GL, "glFinish", None)
geterr = fn(GL, "glGetError", U)
getimg = fn(X, "XGetImage", P, P, L, I, I, U, U, L, I)
pixel = fn(X, "XGetPixel", L, P, I, I)
destroy = fn(X, "XDestroyImage", I, P)
bg = (20, 37, 57)


def close_to(got, want):
    return all(abs(g - w) <= 3 for g, w in zip(got, want))


def unpack(p):
    return tuple((p >> n) & 255 for n in (16, 8, 0))


for repeat, fg in enumerate(((55, 209, 166), (243, 157, 59)), 1):
    clear_color(*(x / 255.0 for x in bg), 1.0)
    clear(0x4000)
    color(*fg)
    begin(4)
    for xy in ((-0.75, -0.7), (0.75, -0.7), (0, 0.8)):
        vertex(*xy)
    end()
    buf = (C.c_ubyte * 4)()
    read(width // 2, height // 2, 1, 1, 0x1908, 0x1401, buf)
    require(geterr() == 0 and close_to(buf[:3], fg), "GPU pixel readback failed")
    swap(d, win)
    finish()
    require(geterr() == 0, "Swap failed")
    for i in range(25):
        time.sleep(0.04)
        sync(d, 0)
        im = getimg(d, win, 0, 0, width, height, L(-1), 2)
        require(im, "X11 window readback unavailable")
        center = unpack(pixel(im, width // 2, height // 2))
        corner = unpack(pixel(im, 7, 7))
        destroy(im)
        if close_to(center, fg) and close_to(corner, bg):
            break
    print("Frame", repeat, "GL", tuple(buf)[:3], "X11", center, "background", corner, flush=True)
    require(close_to(center, fg) and close_to(corner, bg), "The displayed pixels do not match the rendered frame")

make(d, 0, None)
fn(GL, "glXDestroyContext", None, P, P)(d, ctx)
fn(X, "XDestroyWindow", I, P, L)(d, win)
fn(X, "XCloseDisplay", I, P)(d)
print("PASS: Adreno 640 -> OpenGL -> XFCE display")
