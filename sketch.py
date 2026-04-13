# Octet for MicroPython
# This is unreleased software, not for distribution
# (c) Copyright 2026 Fathom Information Design

import math
import time

# from math import pi, tau
from random import random as _random, choice as _choice

from machine import Pin
from picographics import PicoGraphics, DISPLAY_PICO_DISPLAY, PEN_P8
from pimoroni import RGBLED


class Image:
    png = None
    jpeg = None

    # https://forums.pimoroni.com/t/determine-image-size-from-pngdec-jpegdec-in-picographics/28530/2
    width = None
    height = None

    def __init__(self, sketch, filename):
        self.sketch = sketch

        low = filename.lower()
        if low.endswith('.png'):
            from pngdec import PNG
            png = PNG(sketch.display)
            png.open_file(filename)
            self.width = png.get_width()
            self.height = png.get_height()
            self.png = png

        elif low.endswith('.jpg') or low.endswith('.jpeg'):
            from jpegdec import JPEG
            jpeg = JPEG(sketch.display)
            jpeg.open_file(filename)
            self.width = jpeg.get_width()
            self.height = jpeg.get_height()
            self.jpeg = jpeg

    def _draw(self, x, y):
        if self.png:
            self.png.decode(int(x), int(y))
        elif self.jpeg:
            from jpegdec import JPEG_SCALE_FULL
            # self.jpeg.decode(int(x), int(y), JPEG_SCALE_FULL, dither=True)
            self.jpeg.decode(int(x), int(y), JPEG_SCALE_FULL, dither=False)


class Sketch:
    LEFT = 37
    RIGHT = 39

    UP = 38
    DOWN = 40

    BASELINE = 100
    TOP = 101
    BOTTOM = 102

    CORNER = 1
    CORNERS = 2
    CENTER = 3
    RADIUS = 4

    OPEN = 1
    CLOSE = 2

    # arc() modes, along with OPEN (the default)
    CHORD = 2
    PIE = 3
    WEDGE = 4

    ROUND = 'round'  # 1
    SQUARE = 'square'  # 2
    BUTT = 'butt'  # 3
    MITER = 'miter'  # 4
    BEVEL = 'bevel'  # 5

    # PAGE_UP = 33
    # PAGE_DOWN = 34

    BACKSPACE = 8
    DELETE = 127

    # [compat]
    PI = math.pi
    TAU = math.tau

    RADIANS = 1
    DEGREES = 2

    # https://developer.mozilla.org/en-US/docs/Web/API/CanvasRenderingContext2D/globalCompositeOperation
    # REPLACE    = 'copy';  # needs verification
    BLEND      = 'source-over'  # default
    # ADD        = 1 << 1;  # TODO
    # SUBTRACT   = 1 << 2;  # TODO
    # LIGHTEST   = 'lighten';  # needs verification ('lightest' also exists?)
    # DARKEST    = 'darken';  # needs verification ('darkest' does not exist)
    # DIFFERENCE = 'difference'
    # EXCLUSION  = 'exclusion'
    # MULTIPLY   = 'multiply'
    # SCREEN     = 'screen'
    # OVERLAY    = 'overlay'
    # HARD_LIGHT = 'hard-light'
    # SOFT_LIGHT = 'soft-light'
    # DODGE      = 'color-dodge'
    # BURN       = 'color-burn'

    # function _isAvailable(where, what) {
    #   return typeof(where[what]) !== 'undefined';
    # }

    # width;
    # height;

    # TODO this should roughly be the default, need to clean it up
    # _fullSize = true;

    frameCount = 0
    focused = True

    inputX = 0
    inputY = 0

    # mouseX = 0
    # mouseY = 0
    # mouseIsPressed = False

    # touchX;
    # touchY;
    # touchIsPressed = false;

    # const PRESS = 1;
    # const RELEASE = 2;
    # const CLICK = 3;
    # const DRAG = 4;
    # const MOVE = 5;
    # let mouseAction = 0;

    key = 0
    # keyCode;

    # whether to pollute the global (window) namespace with
    # variables like key and mouseX.
    _pollute = False

    #

    _blendMode = BLEND
    _angleMode = RADIANS
    _rectMode = CORNER
    _ellipseMode = CENTER

    _button_a = Pin(12, Pin.IN, Pin.PULL_UP)
    _button_b = Pin(13, Pin.IN, Pin.PULL_UP)
    _button_x = Pin(14, Pin.IN, Pin.PULL_UP)
    _button_y = Pin(15, Pin.IN, Pin.PULL_UP)

    _pressed_a = False
    _pressed_b = False
    _pressed_x = False
    _pressed_y = False


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # CONSTRUCTOR


    def __init__(self):
        display = PicoGraphics(display=DISPLAY_PICO_DISPLAY, pen_type=PEN_P8, rotate=270)
        display.set_backlight(1.0)
        self.width, self.height = display.get_bounds()
        # print(f'{self.width} x {self.height}')
        self.display = display
        self.led(0, 0, 0)  # turn off the led
        # self.loop()


    def size(self, w, h):
        if w == 135 and h == 240:
            if self.width != w:
                # rotate=270 is the default
                self.display = PicoGraphics(display=DISPLAY_PICO_DISPLAY, pen_type=PEN_P8, rotate=270)
                self.width = 135
                self.height = 240
        elif w == 240 and h == 135:
            # rotate=0 is wide, with 'pico display' label (and a/b buttons) to the left
            self.display = PicoGraphics(display=DISPLAY_PICO_DISPLAY, pen_type=PEN_P8, rotate=0)
            self.width = 240
            self.height = 135
        else:
            print(f'{w}x{h} is not a supported size, use 135x240 or 240x135')

        # need to set width/height globally
        # global width, height
        # width = self.width
        # height = self.height

        # globals().update({
        #     'width': self.width,
        #     'height': self.height
        # })
        # print(globals())
        # print(locals())

        # print(f'{self.width} x {self.height}')


    # @property
    # def width(self):
    #     # print(f'getting width prop {self._width}')
    #     return self._width


    # @width.setter
    # def width(self, value):
    #     print('why is width being set?')
    #     self._width = value


    # @property
    # def height(self):
    #     # print(f'getting height prop {self._height}')
    #     return self._height


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .


    penCache = { }


    def hsv(self, h, s, v):
        return self.display.create_pen_hsv(h / 360, s / 100, v / 100)


    def rgb(self, r, g, b):  # each 0..255
        ri = int(r)
        gi = int(g)
        bi = int(b)
        key = ri << 16 | gi << 8 | bi
        pen = self.penCache.get(key, None)
        if not pen:
            # TODO check whether we need to nix palette entries
            pen = self.display.create_pen(ri, gi, bi)
            self.penCache[key] = pen
        return pen


    def gray(self, value):  # 0..100 (0 is white, 100 is black)
        value = Sketch.constrain(Sketch.remap(value, 100, 0, 0, 255), 0, 255)
        return self.rgb(value, value, value)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # FILL/STROKE

    _fill = None
    _stroke = None
    _strokeWeight = 1
    _strokeCap = ROUND
    _strokeJoin = MITER

    _strokeCapSet = set([ 'butt', 'round', 'square' ])
    _strokeJoinSet = set([ 'miter', 'bevel', 'round' ])


    def fill(self, what):
        if what == 'white':
            self.fill(self.rgb(255, 255, 255))
        elif what == 'black':
            self.fill(self.rgb(0, 0, 0))
        elif isinstance(what, str) and what.startswith('#'):
            if len(what) == 4:
                self.fill(self.rgb(int(what[1], 16) << 4,
                                    int(what[2], 16) << 4,
                                    int(what[3], 16) << 4))
            elif len(what) == 7:
                self.fill(self.rgb(int(what[1:3], 16),
                                    int(what[3:5], 16),
                                    int(what[5:7], 16)))
        else:
            self._fill = what
        # self._fillImpl()


    # [compat]
    def noFill(self):
        self.fill(None)


    # def _fillImpl(self):
    #     # this.ctx.fillStyle = this._fill;
    #     pass


    def stroke(self, what):
        if what == 'white':
            self.stroke(self.rgb(255, 255, 255))
        elif what == 'black':
            self.stroke(self.rgb(0, 0, 0))
        elif isinstance(what, str) and what.startswith('#'):
            if len(what) == 4:
                self.stroke(self.rgb(int(what[1], 16) << 4,
                                    int(what[2], 16) << 4,
                                    int(what[3], 16) << 4))
            elif len(what) == 7:
                self.stroke(self.rgb(int(what[1:3], 16),
                                    int(what[3:5], 16),
                                    int(what[5:7], 16)))
        else:
            self._stroke = what


    # [compat]
    def noStroke(self):
        self.stroke(None)


    # def _strokeImpl(self):
    #     # this.ctx.strokeStyle = this._stroke;
    #     pass


    # butt, round, square or BUTT, ROUND, SQUARE
    # https://developer.mozilla.org/en-US/docs/Web/API/CanvasRenderingContext2D/lineJoin
    def strokeCap(self, newCap):
        # SQUARE, PROJECT, ROUND
        if newCap in self._strokeCapSet:
            # self.ctx.lineCap = newCap;
            self._strokeCap = newCap
            self._strokeCapImpl()
        else:
            print("Please use strokeCap(BUTT), strokeCap(ROUND), or strokeCap(SQUARE)")


    def _strokeCapImpl(self):
        pass


    # 'miter', 'bevel', 'round' or MITER, BEVEL, ROUND
    # https://developer.mozilla.org/en-US/docs/Web/API/CanvasRenderingContext2D/lineCap
    def strokeJoin(self, newJoin):
        if newJoin in self._strokeJoinSet:
            # self.ctx.lineJoin = newJoin;
            self._strokeJoin = newJoin
            self._strokeJoinImpl()
        else:
            print("Please use strokeJoin(MITER), strokeJoin(BEVEL), or strokeJoin(ROUND)")


    def _strokeJoinImpl(self):
        pass


    def strokeWeight(self, weight):
        self._strokeWeight = int(weight)  # noooo
        # self.ctx.lineWidth = weight
        # self._strokeWeightImpl()


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # BLEND MODES


    # def blendMode(self, mode):
    #     self._blendMode = mode
    #     self._blendModeImpl()


    # def _blendModeImpl(self):
    #     # this.ctx.globalCompositeOperation = this._blendMode;
    #     pass


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # CLEAR


    def clear(self, what):
        if what == 'white':
            self.clear(self.rgb(255, 255, 255))
        elif what == 'black':
            self.clear(self.rgb(0, 0, 0))
        elif isinstance(what, str) and what.startswith('#'):
            if len(what) == 4:
                self.clear(self.rgb(int(what[1], 16) << 4,
                                    int(what[2], 16) << 4,
                                    int(what[3], 16) << 4))
            elif len(what) == 7:
                self.clear(self.rgb(int(what[1:3], 16),
                                    int(what[3:5], 16),
                                    int(what[5:7], 16)))
        else:
            self.display.set_pen(what)
            self.display.clear()


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # LED

    # https://github.com/pimoroni/pimoroni-pico/blob/main/micropython/examples/pico_display/button_test.py


    _led = None

    # set to led(0, 0, 0) to turn it off
    def led(self, r, g, b):
        if not self._led:
            self._led = RGBLED(6, 7, 8)
        self._led.set_rgb(int(r), int(g), int(b))


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # PRIMITIVES


    # TODO this is slow! (somewhat intentionally) need to implement setPixel()
    def point(self, x, y):
        # if (this._stroke !== null && this._strokeWeight !== 0) {
        # let saveFill = this.ctx.fillStyle;
        # this.ctx.fillStyle = this.ctx.strokeStyle;

        # this.ctx.beginPath();
        # const radius = this._strokeWeight / 2;
        # if (this._strokeCap == ROUND) {
        #     this.ctx.ellipse(x, y, radius, radius, 0, 0, TAU);
        # } else {
        #     this.ctx.fillRect(x - radius, y - radius, this._strokeWeight, this._strokeWeight);
        # }
        # this.ctx.fill();
        # this.ctx.closePath();

        # this.ctx.fillStyle = saveFill;
        # }
        self.line(x, y, x, y)


    def line(self, x1, y1, x2, y2):
        if self._stroke:
            self.display.set_pen(self._stroke)
            self.display.line(int(x1), int(y1), int(x2), int(y2), self._strokeWeight)


    def triangle(self, x1, y1, x2, y2, x3, y3):
        self.beginPath()
        self.vertex(x1, y1)
        self.vertex(x2, y2)
        self.vertex(x3, y3)
        self.endPath(Sketch.CLOSE)


    def quad(self, x1, y1, x2, y2, x3, y3, x4, y4):
        self.beginPath()
        self.vertex(x1, y1)
        self.vertex(x2, y2)
        self.vertex(x3, y3)
        self.vertex(x4, y4)
        self.endPath(Sketch.CLOSE)


    def rectMode(self, newMode):
        if newMode != Sketch.CORNER and newMode != Sketch.CORNERS and newMode != Sketch.CENTER and newMode != Sketch.RADIUS:
            print('Use rectMode() with CORNER, CORNERS, CENTER, or RADIUS')
        else:
            self._rectMode = newMode


    def rect(self, x, y, w, h, mode=None):
        if not mode:
            mode = self._rectMode
        if mode != Sketch.CORNER and mode != Sketch.CORNERS and mode != Sketch.CENTER and mode != Sketch.RADIUS:
            print('The mode for rect() should be CORNER, CORNERS, CENTER, or RADIUS')

        if mode == Sketch.CORNERS:
            w -= x  # get width/height by subtracting x2/y2
            h -= y

        elif mode == Sketch.CENTER:
            x -= w/2
            y -= h/2

        elif mode == Sketch.RADIUS:
            x -= w
            y -= h
            w *= 2
            h *= 2

        ix = int(x)
        iy = int(y)
        iw = int(w)
        ih = int(h)

        if self._fill:
            self.display.set_pen(self._fill)
            self.display.rectangle(ix, iy, iw, ih)

        if self._stroke and self._strokeWeight != 0:
            xw = int(x + w)
            yh = int(y + h)
            self.display.set_pen(self._stroke)
            self.display.line(ix, iy, xw, iy, self._strokeWeight)
            self.display.line(xw, iy, xw, yh, self._strokeWeight)
            self.display.line(xw, yh, ix, yh, self._strokeWeight)
            self.display.line(ix, yh, ix, iy, self._strokeWeight)


    def square(self, x, y, extent, mode=None):
        self.rect(x, y, extent, extent, mode)


    def ellipseMode(self, newMode):
        if newMode != Sketch.CORNER and newMode != Sketch.CORNERS and newMode != Sketch.CENTER and newMode != Sketch.RADIUS:
            print('Use ellipseMode() with CORNER, CORNERS, CENTER, or RADIUS')

        self._ellipseMode = newMode


    def circle(self, x, y, extent, mode=None):
        if self.stroke:
            self.ellipse(x, y, extent, extent, mode)
            return

        # needs to be radius
        if not mode:
            mode = self._ellipseMode

        if mode == Sketch.CORNER:
            extent /= 2  # extent is width, so radius is extent/2
            x -= extent
            y -= extent

        elif mode == Sketch.CORNERS:
            # x is x1, y is y1, extent is x2/y2
            extent = (extent - x) / 2
            x += extent
            y += extent

        elif mode == Sketch.CENTER:
            extent /= 2  # make diameter into radius

        # no changes for RADIUS

        if self._fill:
            self.display.set_pen(self._fill)
            self.display.circle(int(x), int(y), int(extent))

        # TODO bummer
        if self._stroke:
            pass


    def ellipse(self, x, y, w, h, mode=None):
        # print('ellipse() not available, use circle() instead')
        if not mode:
            mode = self._ellipseMode

        if mode == Sketch.CORNER:
            radiusX = w/2
            radiusY = h/2
            x -= radiusX
            y -= radiusY
        elif mode == Sketch.CORNERS:
            radiusX = (w - x) / 2
            radiusY = (h - y) / 2
            x -= radiusX
            y -= radiusY
        elif mode == Sketch.CENTER:
            radiusX = w/2
            radiusY = h/2
        elif mode == Sketch.RADIUS:
            radiusX = w
            radiusY = h

        steps = max(5, int(((w + h) / 2) / 2))

        if self._fill:
            self.display.set_pen(self._fill)
            self.beginPath()
            for i in range(steps):
                theta = i * Sketch.TAU / steps
                self.vertex(x + math.cos(theta) * radiusX,
                            y + math.sin(theta) * radiusY)
            self.endPath()

        if self._stroke:
            self.display.set_pen(self._stroke)
            self.beginPath()
            for i in range(steps):
                theta = i * Sketch.TAU / steps
                self.vertex(x + math.cos(theta) * radiusX,
                            y + math.sin(theta) * radiusY)
            self.endPath(Sketch.CLOSE)


    def arc(self, x, y, extent, start, stop, kind=WEDGE, mode=None):
        if not mode:
            mode = self._ellipseMode

        if start == stop:
            return  # avoid later div by zero

        if mode == Sketch.CORNER:
            radius = extent / 2
            x -= radius
            y -= radius
        elif mode == Sketch.CORNERS:
            radius = (extent - x) / 2
            x -= radius
            y -= radius
        elif mode == Sketch.CENTER:
            radius = extent / 2
        elif mode == Sketch.RADIUS:
            radius = extent

        circumfrence = Sketch.TAU * (stop - start)
        steps = circumfrence
        each = (stop - start) / steps

        # pie is a wedge with a stroke all the way around
        # wedge is only has the stroke on the outside
        # open fills between start and stop, across the shape
        # chord is like open, but also does a stroke to close the line
        if self._fill:
            save_stroke = self._stroke
            self._stroke = None
            self.beginPath()

            theta = start
            for _ in range(steps):
                self.vertex(x + math.cos(theta) * radius,
                            y + math.sin(theta) * radius)
                theta += each

            if kind == Sketch.PIE or kind == Sketch.WEDGE:
                self.vertex(x, y)  # come back to the center

            self.endPath()
            self._stroke = save_stroke

        if self._stroke:
            save_fill = self._fill
            self._fill = None
            self.beginPath()

            theta = start
            for _ in range(steps):
                self.vertex(x + math.cos(theta) * radius,
                            y + math.sin(theta) * radius)
                theta += each

            if kind == Sketch.PIE:
                self.vertex(x, y)  # come back to the center
                self.endPath(Sketch.CLOSE)
            elif kind == Sketch.WEDGE:
                self.endPath(Sketch.OPEN)
            elif kind == Sketch.CHORD:
                self.endPath(Sketch.CLOSE)
            elif kind == Sketch.OPEN:
                self.endPath(Sketch.OPEN)

            self._fill = save_fill


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # PATHS


    _vertices = None


    def beginPath(self):
        self._vertices = [ ]
        # self._curveVertices = None


    def vertex(self, x, y):
        self._vertices.append(( int(x), int(y) ))


    def endPath(self, mode=OPEN):
        if self._fill:
            self.display.set_pen(self._fill)
            self.display.polygon(self._vertices)

        count = len(self._vertices)
        v = self._vertices
        if self._stroke:
            self.display.set_pen(self._stroke)
            for i in range(count-1):
                self.display.line(v[i][0], v[i][1],
                                  v[i+1][0], v[i+1][1],
                                  self._strokeWeight)
            if mode == Sketch.CLOSE:
                self.display.line(v[count-1][0], v[count-1][1],
                                  v[0][0], v[0][1],
                                  self._strokeWeight)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # BEZIER


    # bezierVertex(x2, y2, x3, y3, x4, y4)

    # quadraticVertex(cx, cy, x3, y3)

    # bezierDetail(detail)

    # bezier(x1, y1, x2, y2, x3, y3, x4, y4)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # CATMULL-ROM


    # curveVertex(x, y)

    # curvePoint(a, b, c, d, t)

    # curveTangent(a, b, c, d, t)

    # curveDetail(detail)

    # curveTightness(tightness)

    # curve(x1, y1, x2, y2, x3, y3, x4, y4)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # IMAGE

    # mode can only be CORNER (the default) or CENTER
    def image(self, img, x, y, mode=None):
        if not mode:
            mode = self._rectMode

        if mode == Sketch.CENTER:
            x -= img.width // 2
            y -= img.height // 2
        elif mode == Sketch.CORNERS:
            print('image() with CORNERS is not supported, use CENTER or CORNER')

        img._draw(x, y)


    def loadImage(self, filename):
        return Image(self, filename)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # FONTS/TEXT

    _textAlignX = LEFT
    _textAlignY = BASELINE
    _textFont = None
    _textSize = None  # what was requested
    _textScale = 1  # internal, this is what's passed to the display
    _textSpacing = 1  # internal, used to keep layout and measure calc in sync
    _textLeading = None
    _textBaseline = None  # pixel offset to reach the baseline

    _VECTOR_FONTS = set(['sans', 'gothic', 'cursive', 'serif_italic', 'serif'])


    def textFont(self, name, size=None):
        if name == 'bitmap6':
            self._textFontBitmapImpl(name, 6, size)
        elif name == 'bitmap8':
            self._textFont = name
            self._textFontBitmapImpl(name, 8, size)
        elif name == 'bitmap14_outline':
            self._textFont = name
            self._textFontBitmapImpl(name, 14, size)
        elif name in self._VECTOR_FONTS:
            self._textFont = name
            self._textFontVectorImpl(name, size)
        else:
            print(f'"{name}" is not a known font')


    def _textFontBitmapImpl(self, fontName, bitmapSize, requestedSize):
        self._textFont = fontName
        if requestedSize:
            if requestedSize % bitmapSize != 0:
                print(f'When using {fontName}, the size must be a multiple of {bitmapSize} ({bitmapSize*2}, {bitmapSize*3}, etc)')
                requestedSize = None
            else:
                self._textSize = requestedSize
                self._textScale = requestedSize // bitmapSize

        if not requestedSize:
            self._textSize = bitmapSize
            self._textScale = 1

        # "These are aligned from their top-left corner."
        self._textBaseline = bitmapSize * self._textScale

        # leading is on thin ice
        self._textLeading = 5 * self._textSize / 4


    def _textFontVectorImpl(self, fontName, requestedSize=12):
        self._textFont = fontName
        self._textSize = requestedSize
        self._textScale = requestedSize / 20

        # Vector (Hershey) fonts. These are aligned horizontally (x)
        # to their left edge, but vertically (y) to their midline excluding
        # descenders [i.e., aligned at top edge of lower case letter m].
        # At scale=1, the top edge of upper case letters is 10 pixels above
        # the specified y, text baseline is 10 pixels below the specified y,
        # and descenders go down to 20 pixels below the specified y.
        self._textBaseline = requestedSize / 2

        # leading is on thin ice
        self._textLeading = 5 * self._textSize / 4


    def textLeading(self, amount):
        self._textLeading = amount


    def text(self, text, x, y):
        self.display.set_font(self._textFont)
        self.display.set_pen(self._fill)
        # print(f'base is {self._textBaseline}')
        y -= self._textBaseline

        if text.find('\n') != -1:
            lines = text.split('\n')

            alignY = self._textAlignY
            if alignY != Sketch.BASELINE:
                blockH = self.textAscent() + (len(lines) - 1) * self._textLeading
                if alignY == Sketch.CENTER:
                    y -= blockH / 2  # TODO probably not right, but zzz
                elif alignY == Sketch.BOTTOM:
                    y -= blockH
            for line in lines:
                self._textImpl(line, x + self._textOffsetX(line), y)
                y += self._textLeading

        else:
            x += self._textOffsetX(text)
            if self._textAlignY == Sketch.CENTER:
                y += self.textAscent() / 2
            elif self._textAlignY == Sketch.TOP:
                y += self.textAscent()
            elif self._textAlignY == Sketch.BOTTOM:
                y -= self.textDescent()

            self._textImpl(text, x, y)


    def _textOffsetX(self, text):
        if self._textAlignX == Sketch.CENTER:
            return -self.textWidth(text) // 2
        elif self._textAlignX == Sketch.RIGHT:
            return -self.textWidth(text)
        return 0


    # draw left-aligned text from the baseline at x, y
    def _textImpl(self, text, x, y):
        # display.text(text, x, y, wordwrap, scale, angle, spacing)
        self.display.text(text, int(x), int(y), 10000, self._textScale, 0, self._textSpacing)


    # textRect(str, x1, y1, x2, y2, mode=CORNER)


    def textAscent(self):
        return self._textSize


    def textDescent(self):
        return self._textSize / 3  # uhh


    def textAlign(self, align, alignY=BASELINE):
        if (align == Sketch.LEFT or align == Sketch.CENTER or align == Sketch.RIGHT):
            self._textAlignX = align
            if alignY == Sketch.BASELINE or alignY == Sketch.CENTER or alignY == Sketch.TOP or alignY == Sketch.BOTTOM:
                self._textAlignY = alignY
            else:
                print(f'textAlign(..., {alignY}) should be BASELINE, CENTER, TOP, or BOTTOM')
                self._textAlignY = Sketch.BASELINE
        else:
            print(f'textAlign({align}, ...) should be LEFT, CENTER, or RIGHT')


    def textWidth(self, text):
        # display.measure_text(text, scale, spacing, fixed_width)
        return self.display.measure_text(text, self._textScale, self._textSpacing, False)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .


    def clipRect(self, x, y, w, h, mode=CORNER):
        if mode == Sketch.CORNERS:
            w -= x  # x2 was passed in, subtract x to make it w
            h -= y  # same as above
        elif mode == Sketch.CENTER:
            x -= w / 2
            y -= h / 2

        self.display.set_clip(x, y, w, h)


    def noClip(self):
        self.display.remove_clip()


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .


    # push()

    # pop()

    # translate(tx, ty)

    # scale(a, b)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # ANGLES


    def angleMode(self, newMode):
        if newMode == Sketch.RADIANS or newMode == Sketch.DEGREES:
            self._angleMode = newMode

        else:
            print('Use angleMode() with DEGREES or RADIANS.')


    def rotate(self, theta):
        # https://developer.mozilla.org/en-US/docs/Web/API/CanvasRenderingContext2D/rotate
        if self._angleMode == Sketch.DEGREES:
            theta *= math.pi / 180

        # this.ctx.rotate(theta);


    def sin(self, theta):
        return math.sin(math.radians(theta) if self._angleMode == Sketch.DEGREES else theta)


    def cos(self, theta):
        return math.cos(math.radians(theta) if self._angleMode == Sketch.DEGREES else theta)


    def tan(self, theta):
        return math.tan(math.radians(theta) if self._angleMode == Sketch.DEGREES else theta)


    def asin(self, value):
        theta = math.asin(value)
        return math.degrees(theta) if self._angleMode == Sketch.DEGREES else theta


    def acos(self, value):
        theta = math.acos(value)
        return math.degrees(theta) if self._angleMode == Sketch.DEGREES else theta


    def atan(self, value):
        theta = math.atan(value)
        return math.degrees(theta) if self._angleMode == Sketch.DEGREES else theta


    def atan2(self, y, x):
        theta = math.atan2(y, x)
        return math.degrees(theta) if self._angleMode == Sketch.DEGREES else theta


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .


    _elapsedStart = time.time()

    # number of seconds elapsed since start of sketch
    def elapsed(self):
        # return (new Date().getTime() - this._elapsedStart) / 1000
        return time.time() - self._elapsedStart


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # FILE I/O


    def loadJSON(location):
        import json
        with open(location) as f:
            return json.load(f)


    # loadXML(location)


    def loadStrings(location):
        with open(location) as f:
            return f.readlines()


    # loadTable(location, ...options)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .


    # cursor(name)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .


    # canvasRatio()

    # ratioX(x)

    # ratioY(y)

    # screenRatioX(x)

    # screenRatioY(y)

    # matte(color)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .


    _looping = False
    _frameRateTarget = 30
    _frameRateMillis = int(1000 / _frameRateTarget)
    # _frameRateSeconds = 1.0 / _frameRateTarget
    _frameRateActual = _frameRateTarget
    _lastFrameStart = 0


    def frameRate(self, fps):
        self._frameRateMillis = int(1000 / fps)


    def getFrameRate(self):
        # if self.elapsed() > 0:
        #     print(f'running for {self.elapsed():.1f}, avg fps {self.frameCount / self.elapsed()}')
        return self._frameRateActual


    def loop(self):
        if not self._looping:
            self._looping = True
            # self._lastFrameStart = time.time()
            self._lastFrameStart = time.ticks_ms()

            while self._looping:
                self._handleDraw()
                # t = time.time()
                t = time.ticks_ms()
                # frameTime = t - self._lastFrameStart
                frameTime = time.ticks_diff(t, self._lastFrameStart)
                extra = self._frameRateMillis - frameTime
                if extra > 0:
                    # print(f'took {frameTime} but only need {self._frameRateMillis}, sleeping for {extra}')
                    time.sleep_ms(extra)
                    frameTime = self._frameRateMillis
                # else:
                #     print(f'lost {extra} on that one, no sleep (target {self._frameRateMillis} but took {frameTime})')

                # if delta > 0:
                #     print(f'delta = {delta}, extra = {extra}, rate = {1/delta}')
                if frameTime != 0:
                    self._frameRateActual = (self._frameRateActual * 0.9) + ((1000 / frameTime) * 0.1)
                self._lastFrameStart = t


    def noLoop(self):
        self._looping = False


    def redraw(self):
        # ignore if we're already trying to draw
        if not self._looping:
            # ignore redraw() calls before setup() and first draw() have run
            if self.frameCount > 1:
                self._handleDraw()


    def setup(self):
        print('built-in setup()')


    def draw(self):
        print('built-in draw()')


    def _handleDraw(self):
        self._checkButtons()

        if self.frameCount == 0:
            self.setup()
        else:
            self.draw()

        self.display.update()
        self.frameCount += 1


    # https://github.com/pimoroni/pimoroni-pico/blob/main/micropython/examples/pico_display/button_test.py
    def _checkButtons(self):
        if self._button_a.value() == 0:  # pressed
            if not self._pressed_a:
                self._pressed_a = True
                self.buttonPress('A')
        elif self._pressed_a:  # if not pressed, but was
            self.buttonRelease('A')
            self._pressed_a = False

        if self._button_b.value() == 0:
            if not self._pressed_b:
                self._pressed_b = True
                self.buttonPress('B')
        elif self._pressed_b:
            self.buttonRelease('B')
            self._pressed_b = False

        if self._button_x.value() == 0:
            if not self._pressed_x:
                self._pressed_x = True
                self.buttonPress('X')
        elif self._pressed_x:
            self.buttonRelease('X')
            self._pressed_x = False

        if self._button_y.value() == 0:
            if not self._pressed_y:
                self._pressed_y = True
                self.buttonPress('Y')
        elif self._pressed_y:
            self.buttonRelease('Y')
            self._pressed_y = False


    def buttonPress(self, button):
        # print(f'pressed {button}')
        pass


    def buttonRelease(self, button):
        # print(f'released {button}')
        pass


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # MATH


    @staticmethod
    def remap(value, istart, istop, ostart, ostop):
        return ostart + (ostop - ostart) * ((value - istart) / (istop - istart))


    @staticmethod
    def norm(value, low, high):
        return (value - low) / (high - low)


    @staticmethod
    def constrain(value, min, max):
        if value < min:
            return min
        elif value > max:
            return max
        return value


    # TOO js does a vec version of this too
    def dist(x1, y1, x2, y2):
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)


    def mag(a, b):
        return math.sqrt(a**2 + b**2)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # RANDOM


    @staticmethod
    def random(v1, v2=None):
        if v2:
            return v1 + _random() * (v2 - v1)
        else:
            return _random() * v1


    @staticmethod
    def choice(arg):
        if isinstance(arg, int):
            return _choice(range(arg))
        else:
            return _choice(arg)


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # TIME

    # https://docs.micropython.org/en/latest/library/time.html#time.localtime
    # (year, month, mday, hour, minute, second, weekday, yearday) = time.localtime()


    def year():
        return time.localtime()[0]  # 2014


    def month():
        return time.localtime()[1]  # 1 through 12


    def day():
        return time.localtime()[2]


    def hour():
        return time.localtime()[3]


    def minute():
        return time.localtime()[4]


    def second():
        return time.localtime()[5]


    # could hack something together using time.ticks_ms(), but tricky
    # def millis():
    #     return datetime.now().microsecond // 100


    # . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

    # TEMPORARY

#     @staticmethod
#     def connect_wifi()
#     import WIFI_CONFIG
# from network_manager import NetworkManager

    @staticmethod
    def urlopen(url, data=None, method="GET"):
        import usocket
        # import socket

        if data is not None and method == "GET":
            method = "POST"
        try:
            proto, dummy, host, path = url.split("/", 3)
        except ValueError:
            proto, dummy, host = url.split("/", 2)
            path = ""
        if proto == "http:":
            port = 80
        elif proto == "https:":
            # import ussl
            import ssl
            port = 443
        else:
            raise ValueError("Unsupported protocol: " + proto)

        if ":" in host:
            host, port = host.split(":", 1)
            port = int(port)

        ai = usocket.getaddrinfo(host, port, 0, usocket.SOCK_STREAM)
        ai = ai[0]

        s = usocket.socket(ai[0], ai[1], ai[2])
        try:
            s.connect(ai[-1])
            if proto == "https:":
                s = ssl.wrap_socket(s, server_hostname=host)

            s.write(method)
            s.write(b" /")
            s.write(path)
            s.write(b" HTTP/1.0\r\nHost: ")
            s.write(host)
            s.write(b"\r\n")

            if data:
                s.write(b"Content-Length: ")
                s.write(str(len(data)))
                s.write(b"\r\n")
            s.write(b"\r\n")
            if data:
                s.write(data)

            l = s.readline()
            l = l.split(None, 2)
            #print(l)
            status = int(l[1])
            while True:
                l = s.readline()
                if not l or l == b"\r\n":
                    break
                #print(l)
                if l.startswith(b"Transfer-Encoding:"):
                    if b"chunked" in l:
                        raise ValueError("Unsupported " + l)
                elif l.startswith(b"Location:"):
                    raise NotImplementedError("Redirects not yet supported")
        except OSError:
            s.close()
            raise

        return s

    @staticmethod
    def loadJSON(url):
        import json
        response = Sketch.urlopen(url)
        text = response.read()
        return json.loads(text)


    @staticmethod
    def wifi_status(mode, status, ip):
        if status is not None:
            if status:
                print('Wi-Fi connected')
            else:
                print('Wi-Fi failed')


    @staticmethod
    def check_memory():
        # google slop
        import gc

        # Optional: Force a garbage collection to free up memory first
        gc.collect()

        # Get free and allocated memory in bytes
        mem_free = gc.mem_free()
        mem_alloc = gc.mem_alloc()
        total_heap = mem_free + mem_alloc

        print(f"Total heap size: {total_heap} bytes")
        print(f"Allocated memory: {mem_alloc} bytes")
        print(f"Free memory: {mem_free} bytes")


    @staticmethod
    def connect_wifi():
        import uasyncio
        from network_manager import NetworkManager
        import WIFI_CONFIG

        print('Connecting Wi-Fi...')
        network_manager = NetworkManager(WIFI_CONFIG.COUNTRY, status_handler=Sketch.wifi_status)
        uasyncio.get_event_loop().run_until_complete(network_manager.client(WIFI_CONFIG.SSID, WIFI_CONFIG.PSK))


    @staticmethod
    def init_time_die_trying():
        import ntptime
        attempts = 5
        while attempts > 0:
            try:
                ntptime.settime()
                return
            except OSError as e:
                # if this was our last try, or it's not a timeout
                if attempts == 0 or e.args[0] != 110: # ETIMEDOUT
                    raise e
                print('NTP timed out, trying again...')
                time.sleep(0.1)
                attempts -= 1


    @staticmethod
    def init_time():
        import time
        # import network
        # import machine

        # # Wi-Fi credentials
        # SSID = "YOUR_SSID"
        # PASSWORD = "YOUR_PASSWORD"

        # # Connect to Wi-Fi
        # wlan = network.WLAN(network.STA_IF)
        # wlan.active(True)
        # wlan.connect(SSID, PASSWORD)

        # while not wlan.isconnected():
        #     time.sleep(0.5)
        # print(f"Connected! IP: {wlan.ifconfig()[0]}")

        # brief wait so that wi-fi doesn't time out if just connected
        # time.sleep(0.1)

        # Sync time with NTP (time is in UTC)
        try:
            Sketch.init_time_die_trying()
            print("Time synced with NTP")
        except Exception as e:
            print(f"Failed to sync time: {e}")

        # Get the current time (UTC)
        current_time_utc = time.localtime()
        print(f"UTC time tuple: {current_time_utc}")

        # # Adjust for local time zone (e.g., UTC+1 hour = 3600 seconds)
        # # MicroPython doesn't have built-in time zone support
        # # TIME_OFFSET_SECONDS = 3600
        # EDT_OFFSET_SECONDS = -14400
        # now = time.time() + EDT_OFFSET_SECONDS
        # local_time = time.localtime(now)
        # # print(f"Local time tuple: {local_time}")

        # # Format the time for display (Year-Month-Day Hour:Minute:Second)
        # year, month, day, hour, minute, second, _, _ = local_time
        # formatted_time = "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
        #     year, month, day, hour, minute, second
        # )
        # print(f"Formatted time: {formatted_time}")
