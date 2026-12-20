"""Three visual layers for Part B: a 3D world, attached labels, flat models.

This small ManimL adapter keeps renderer details out of the lesson scenes.
"""

import numpy as np
from manim import DEGREES, DOWN, Scene, Tex, ThreeDScene, UP, VGroup, VMobject
from style import INK, SCALE_TICK


def fixed(mob):
    """Flat material: bypass the 3D camera and depth buffer."""
    mob.fix_in_frame()
    mob.deactivate_depth_test()
    return mob


def add_market_objects(scene, *mobjects, **kwargs):
    """Preserve flat glyphs while giving world geometry real depth.

    Assigned as add() on each scene, so FadeIn/Write also use this rule.
    ThreeDScene's recursive triangulation is for the world, not SVG text.
    """
    for mob in mobjects:
        if mob.is_fixed_in_frame():
            Scene.add(scene, mob)
        else:
            ThreeDScene.add(scene, mob, **kwargs)
            # A world Group can contain vector lines/borders. ManimL applies
            # this flag to VGroup children, but misses children of plain Group.
            # WebGPU needs the explicit 3D path even for an unfilled line.
            for child in mob.get_family():
                if isinstance(child, VMobject):
                    child.use_triangulated_fill = True
    return scene


def camera_home(scene):
    """A stable, shallow 3D view. No camera orbit while students read."""
    scene.set_camera_orientation(phi=55 * DEGREES, theta=-8 * DEGREES,
                                 focal_distance=50)


def screen_point(frame, point):
    """Project a world anchor using the same perspective as ManimL's shader."""
    p = frame.to_fixed_frame_point(point)
    distance = frame.get_focal_distance() / frame.get_scale()
    return np.array([p[0], p[1], 0]) / (1 - p[2] / distance)


def attached_label(scene, body, text):
    """One upright label that follows its own restored body after a seek."""
    lines = text.split('|')
    if len(lines) > 1:
        label = VGroup(*[Tex(line.strip()) for line in lines])
        label.arrange(DOWN, buff=0.08)
    else:
        label = Tex(text)
    label = fixed(label.scale(SCALE_TICK).set_color(INK))
    label.anchor = body
    label.offset = UP * (0.65 if len(lines) > 1 else 0.43)

    def follow(mob):
        # Read the anchor from the label, rather than closing over the old body.
        mob.move_to(screen_point(scene.camera.frame, mob.anchor.get_center())
                    + mob.offset)

    label.add_updater(follow)
    label.update()
    return label
