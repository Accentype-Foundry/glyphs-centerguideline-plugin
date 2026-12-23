# encoding: utf-8

###########################################################################################################
#
# General Plugin: Enhanced Center Guideline
#
# Read the docs:
# https://github.com/schriftgestalt/GlyphsSDK/tree/master/Python%20Templates/General%20Plugin
#
###########################################################################################################

from __future__ import division, print_function, unicode_literals
import objc
import math
from GlyphsApp import Glyphs, EDIT_MENU, GSNode, GSGuide, Message
from GlyphsApp.plugins import GeneralPlugin
from AppKit import NSMenuItem, NSAlert, NSEventModifierFlagCommand, NSEventModifierFlagOption, NSEventModifierFlagControl

# Geometry
# A point is an (x, y) tuple, a line is a (point, angle in degrees) pair.

# Averages 2 guide angles. A line at 1° and one at 179° are nearly the same,
# so the answer should be 0°, not 90°.
def mean_angle(a, b):
    """Mean of two line angles, taken modulo 180 (1 and 179 give 0, not 90)."""
    d = (b - a) % 180
    if d > 90:
        d -= 180
    return (a + d / 2) % 180


# Which way does the line from p to q lean? Gives an angle from 0 to 180.
def segment_angle(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180


# The spot right in the middle of all the points (a simple average).
def midpoint(points):
    return (
        sum(p[0] for p in points) / len(points),
        sum(p[1] for p in points) / len(points),
    )


# You picked the four corners of a stroke. Which way is the stroke going?
def stroke_angle(points):
    """
    Stroke direction from 4 points (two edges of a stroke):
    the longer pair of opposite sides is taken as the edges.
    """
    # Walk around the centre to put the corners in order, so we get the real sides
    # and not the diagonals.
    cx, cy = midpoint(points)
    p = sorted(points, key=lambda q: math.atan2(q[1] - cy, q[0] - cx))
    sides = [(p[i], p[(i + 1) % 4]) for i in range(4)]

    # The longer pair of opposite sides is the stroke itself, the shorter one is its ends.
    # Average the angles of the two long sides.
    def total_length(pair):
        return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in pair)

    first, second = max((sides[0], sides[2]), (sides[1], sides[3]), key=total_length)
    return mean_angle(segment_angle(*first), segment_angle(*second))


# 2 guides selected: the new one goes halfway between their handles.
def guide_from_two_guides(line1, line2, orientation):
    # The new guide's handle sits halfway between the 2 selected handles
    position = midpoint([line1[0], line2[0]])
    if orientation == "horizontal":
        return position, 0
    if orientation == "vertical":
        return position, 90
    angle = mean_angle(line1[1], line2[1])
    if orientation == "diagonal_perpendicular":
        angle = (angle + 90) % 180
    return position, angle


# One node and one guide: place the new guide between the node and the guide's handle.
def guide_from_node_and_guide(node, line, orientation):
    anchor, guide_angle = line
    middle = midpoint([node, anchor])
    if orientation == "horizontal":
        return (node[0], middle[1]), 0
    if orientation == "vertical":
        return (middle[0], node[1]), 90
    if orientation == "diagonal_between_lines":
        return middle, guide_angle
    return middle, (guide_angle + 90) % 180


# Only nodes selected: the guide runs through their middle.
# For diagonals, the angle comes from the shape the nodes make.
def guide_from_nodes(points, orientation):
    center = midpoint(points)
    if orientation == "horizontal":
        return center, 0
    if orientation == "vertical":
        return center, 90
    if orientation == "diagonal_perpendicular":
        return center, (segment_angle(points[0], points[-1]) + 90) % 180
    if len(points) == 4:
        return center, stroke_angle(points)
    if len(points) > 4:
        by_x = sorted(points, key=lambda p: p[0])
        return center, segment_angle(midpoint(by_x[:2]), midpoint(by_x[-2:]))
    return center, segment_angle(points[0], points[-1])


# The plugin itself
class EnhancedCenterGuideline(GeneralPlugin):

    @objc.python_method
    def settings(self):
        """
        Plugin name localization shown in the Glyphs UI.
        """
        self.name = Glyphs.localize({
            'en': 'Enhanced Center Guideline',
            'hu': 'Továbbfejlesztett segédvonal középvezetéshez',
            'de': 'Verbesserte Mittellinienführung',
            'fr': 'Guide de centre amélioré',
            'es': 'Guía central mejorada',
            'pt': 'Guia central aprimorada',
            'zh': '增强型中心辅助线'
        })

    # Adds the menu item to Edit, with its shortcut
    @objc.python_method
    def start(self):
        """
        Creates a new menu item in the Edit menu with shortcut:
        Command + Option + Control + G
        """
        newMenuItem = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(self.name + "…", self.showWindow_, "g")
        newMenuItem.setTarget_(self)
        newMenuItem.setKeyEquivalentModifierMask_(NSEventModifierFlagCommand | NSEventModifierFlagOption | NSEventModifierFlagControl)
        Glyphs.menu[EDIT_MENU].append(newMenuItem)

    # A little popup
    @objc.python_method
    def chooseOrientation(self):
        """
        Returns a string identifier, or None if Cancel is pressed.
        """
        alert = NSAlert.alloc().init()
        alert.setMessageText_("Guideline Orientation")
        alert.setInformativeText_("Select the orientation for the new guideline:")
        for title in ("Horizontal", "Vertical", "Diagonal (perpendicular)", "Diagonal (between lines)", "Cancel"):
            alert.addButtonWithTitle_(title)

        return {
            1000: "horizontal",
            1001: "vertical",
            1002: "diagonal_perpendicular",
            1003: "diagonal_between_lines",
        }.get(alert.runModal())

    # Runs when user click the menu item or hit the shortcut.
    # No font open? Then there's nothing to do.
    def showWindow_(self, sender):
        """
        Runs when the menu item or shortcut is triggered.
        """
        font = Glyphs.font
        if not font or not font.selectedLayers:
            return
        layer = font.selectedLayers[0]

        # Grab the selected nodes and guides as plain numbers, which are easier to work with.
        nodes = [(n.position.x, n.position.y) for n in layer.selection if isinstance(n, GSNode)]
        guides = [((g.position.x, g.position.y), g.angle) for g in layer.selection if isinstance(g, GSGuide)]

        # Too little selected, or too many guides? Say so instead of guessing.
        if len(guides) > 2 or len(nodes) + len(guides) < 2:
            Message("🤓 Select 2 guides, 1 node and 1 guide, or 2 nodes.", "Enhanced Center Guideline")
            return

        # Ask for the type, bail out on Cancel, then pick the math that fits the selection.
        orientation = self.chooseOrientation()
        if not orientation:
            return

        if len(guides) == 2:
            position, angle = guide_from_two_guides(guides[0], guides[1], orientation)
        elif len(guides) == 1 and len(nodes) == 1:
            position, angle = guide_from_node_and_guide(nodes[0], guides[0], orientation)
        else:
            position, angle = guide_from_nodes(nodes, orientation)

        # Create the guide and drop it into the layer.
        newGuide = GSGuide()
        newGuide.position = position
        newGuide.angle = angle
        layer.guides.append(newGuide)

    @objc.python_method
    def __file__(self):
        """
        Required by Glyphs plugin system.
        Do not modify.
        """
        return __file__
