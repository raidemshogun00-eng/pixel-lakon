"""Local drawing coordinates and variable-width bands on a native RGBA grid."""
from math import hypot
from PIL import ImageDraw


class Grid:
    def __init__(self, image, inks, origin=(0, 0)):
        self.image = image
        self.inks = inks
        self.draw = ImageDraw.Draw(image)
        self.x, self.y = origin

    def at(self, pt):
        return Grid(self.image, self.inks, self.xy(pt))

    def xy(self, pt):
        return self.x + pt[0], self.y + pt[1]

    def poly(self, color, *points):
        self.draw.polygon([self.xy(pt) for pt in points], self.inks[color])

    def line(self, color, *points):
        self.draw.line([self.xy(pt) for pt in points], self.inks[color])

    def stamp(self, x, y, *rows):
        for dy, row in enumerate(rows):
            for dx, color in enumerate(row):
                if color != ".":
                    self.draw.point((self.x + x + dx, self.y + y + dy), self.inks[color])

    def band(self, color, a, b, *sections):
        """At each fraction along a bone specify the two signed edge offsets."""
        pts = [edge(a, b, f, right) for f, _, right in sections]
        pts.extend(edge(a, b, f, left) for f, left, _ in reversed(sections))
        self.poly(color, *pts)


def edge(a, b, t, width):
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    scale = width / hypot(dx, dy)
    return round(x + dx * t + dy * scale), round(y + dy * t - dx * scale)
