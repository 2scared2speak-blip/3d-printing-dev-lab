"""Writing STL (shape only) and 3MF (shape, parts and colours)."""
import zipfile
from pathlib import Path
from xml.sax.saxutils import quoteattr

from .check import require_ok

OUT = Path(__file__).resolve().parent.parent / "models"


def save_stl(mesh, name, folder=None, floating=False):
    """Check the mesh, then write a binary STL into models/.

    floating=True is for one colour of a multicolour set: it keeps its height so that all
    the parts still line up when they are imported together.
    """
    require_ok(_grounded(mesh) if floating else mesh, name)
    folder = Path(folder or OUT)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.stl"
    mesh.export(path)
    print(f"  wrote {path}")
    return path


def save_3mf(parts, name, folder=None):
    """Write one object made of several coloured parts.

    parts: list of (part_name, mesh, "#RRGGBB"). All meshes share one origin, so they
    stay aligned. Slicer filament 1 is suggested for the first part, 2 for the second...
    The colour data uses the 3MF core specification; the filament numbers use the small
    settings file that slicers of the Bambu/Orca family (Creality Print is one) read.
    """
    folder = Path(folder or OUT)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.3mf"
    n = len(parts)
    colors = "".join(f"<base name={quoteattr(p)} displaycolor={quoteattr(c.upper() + 'FF')}/>"
                     for p, _, c in parts)
    objects, components, settings = [], [], []
    for i, (part, mesh, _) in enumerate(parts, start=1):
        require_ok(mesh if mesh.bounds[0][2] < 0.01 else _grounded(mesh), f"{name}/{part}")
        v = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in mesh.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in mesh.faces)
        objects.append(f'<object id="{i}" type="model" name={quoteattr(part)} pid="100" '
                       f'pindex="{i-1}"><mesh><vertices>{v}</vertices><triangles>{t}'
                       f'</triangles></mesh></object>')
        components.append(f'<component objectid="{i}"/>')
        settings.append(f'<part id="{i}" subtype="normal_part"><metadata key="name" '
                        f'value={quoteattr(part)}/><metadata key="extruder" value="{i}"/></part>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<metadata name="Title">{name}</metadata><resources>'
             f'<basematerials id="100">{colors}</basematerials>{"".join(objects)}'
             f'<object id="{n+1}" type="model" name={quoteattr(name)}><components>'
             f'{"".join(components)}</components></object></resources>'
             f'<build><item objectid="{n+1}"/></build></model>')
    config = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config><object id="{n+1}"><metadata '
              f'key="name" value={quoteattr(name)}/><metadata key="extruder" value="1"/>'
              f'{"".join(settings)}</object></config>')
    types = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats'
             '.org/package/2006/content-types"><Default Extension="rels" ContentType="application/'
             'vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType'
             '="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config"'
             ' ContentType="text/xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxml'
            'formats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" '
            'Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            '</Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", config)
    print(f"  wrote {path}")
    return path


def _grounded(mesh):
    """Copy of a part that floats above the bed because it sits on another part."""
    m = mesh.copy()
    m.apply_translation((0, 0, -m.bounds[0][2]))
    return m
