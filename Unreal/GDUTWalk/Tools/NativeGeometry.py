"""Geometry settings shared by fresh imports and asset audits.

UE's automatic Nanite fallback can remove rails and narrow stair treads
even when its relative-error field is zero. Select a target explicitly.
"""
import unreal as u

WALKABLE=('00','01','02','03','04','05','06','07','08','13','20','22')
CLOSE=('15','16','19','21','24')

def glazing_collision(mesh):
    # The screen and the glass guard are single sheets. The material is
    # two-sided, but Chaos triangle queries need the collision flag as well.
    body=mesh.get_editor_property('body_setup')
    if body is None:
        raise RuntimeError("Glazing mesh has no body setup")
    body.set_editor_property('double_sided_geometry',True)

def settings(mesh,layer):
    if layer=='16':
        glazing_collision(mesh)
    system=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    opts=system.get_nanite_settings(mesh)
    if layer in CLOSE or layer=='14':
        opts.set_editor_property('enabled',False)
    elif layer in WALKABLE:
        opts.set_editor_property('enabled',True)
        opts.set_editor_property('fallback_target',u.NaniteFallbackTarget.PERCENT_TRIANGLES)
        opts.set_editor_property('fallback_percent_triangles',1.)
        opts.set_editor_property('fallback_relative_error',0.)
        opts.set_editor_property('explicit_tangents',True)
    elif layer=='23':
        # The masonry and door leaves own collision. Detailed jambs and
        # room contents are a separate, occlusion-culled Nanite layer.
        opts.set_editor_property('enabled',True)
        opts.set_editor_property('fallback_target',u.NaniteFallbackTarget.PERCENT_TRIANGLES)
        opts.set_editor_property('fallback_percent_triangles',.09)
        opts.set_editor_property('explicit_tangents',True)
    elif layer in ('17','18'):
        opts.set_editor_property('enabled',True)
        opts.set_editor_property('fallback_target',u.NaniteFallbackTarget.PERCENT_TRIANGLES)
        opts.set_editor_property('fallback_percent_triangles',.026 if layer=='17' else .009)
        if layer=='18':
            opts.set_editor_property('shape_preservation',u.NaniteShapePreservation.PRESERVE_AREA)
        opts.set_editor_property('explicit_tangents',True)
    else:return
    system.set_nanite_settings(mesh,opts,True)
