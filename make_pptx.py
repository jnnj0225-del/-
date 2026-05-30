"""
Create EPA_figure4.pptx with the figure embedded as an SVG vector object.
In PowerPoint 2016+: right-click the image → "Convert to Shape" (図形に変換)
to get fully editable individual shapes.
"""
import io, os, shutil, zipfile
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Emu

PNG_PATH = '/home/user/EPA_figure4.png'
SVG_PATH = '/home/user/EPA_figure4.svg'
TMP_PPTX = '/tmp/epa_tmp.pptx'
OUT_PPTX = '/home/user/EPA_figure4.pptx'

# ── figure aspect ratio (22 × 15 inches at dpi=150) ──────────────────────────
FIG_W = 22.0
FIG_H = 15.0

# ── Step 1: build base PPTX with PNG fallback ─────────────────────────────────
prs = Presentation()
prs.slide_width  = Inches(FIG_W)
prs.slide_height = Inches(FIG_H)

slide = prs.slides.add_slide(prs.slide_layouts[6])   # blank layout
pic   = slide.shapes.add_picture(PNG_PATH, 0, 0,
                                  Inches(FIG_W), Inches(FIG_H))
prs.save(TMP_PPTX)

# ── Step 2: unzip, inject SVG, patch XML ──────────────────────────────────────
TMP_DIR = '/tmp/pptx_svg_work'
if os.path.exists(TMP_DIR):
    shutil.rmtree(TMP_DIR)
os.makedirs(TMP_DIR)

with zipfile.ZipFile(TMP_PPTX, 'r') as z:
    z.extractall(TMP_DIR)

# 2a. Copy SVG into media folder
media_dir = os.path.join(TMP_DIR, 'ppt', 'media')
svg_dest  = os.path.join(media_dir, 'epa_figure.svg')
shutil.copy(SVG_PATH, svg_dest)

# 2b. Add SVG to [Content_Types].xml
ct_path = os.path.join(TMP_DIR, '[Content_Types].xml')
ct_tree = etree.parse(ct_path)
ct_root = ct_tree.getroot()
CT_NS   = 'http://schemas.openxmlformats.org/package/2006/content-types'
has_svg = any(el.get('Extension') == 'svg' for el in ct_root)
if not has_svg:
    d = etree.SubElement(ct_root, f'{{{CT_NS}}}Default')
    d.set('Extension', 'svg')
    d.set('ContentType', 'image/svg+xml')
ct_tree.write(ct_path, xml_declaration=True, encoding='UTF-8', standalone=True)

# 2c. Add SVG relationship to slide1.xml.rels
rels_path = os.path.join(TMP_DIR, 'ppt', 'slides', '_rels', 'slide1.xml.rels')
rels_tree = etree.parse(rels_path)
rels_root = rels_tree.getroot()
existing  = [el.get('Id') for el in rels_root]
max_n     = max((int(r[3:]) for r in existing if r.startswith('rId')), default=0)
svg_rId   = f'rId{max_n + 1}'
rel_elem  = etree.SubElement(rels_root, 'Relationship')
rel_elem.set('Id',     svg_rId)
rel_elem.set('Type',   'http://schemas.openxmlformats.org/officeDocument/'
                        '2006/relationships/image')
rel_elem.set('Target', '../media/epa_figure.svg')
rels_tree.write(rels_path, xml_declaration=True, encoding='UTF-8', standalone=True)

# 2d. Patch slide1.xml: add <asvg:svgBlip> extension inside <a:blip>
slide_path = os.path.join(TMP_DIR, 'ppt', 'slides', 'slide1.xml')
slide_tree = etree.parse(slide_path)
slide_root = slide_tree.getroot()

NS_A    = 'http://schemas.openxmlformats.org/drawingml/2006/main'
NS_ASVG = 'http://schemas.microsoft.com/office/drawing/2016/SVG/main'
NS_R    = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'

for blip in slide_root.findall(f'.//{{{NS_A}}}blip'):
    if blip.find(f'.//{{{NS_ASVG}}}svgBlip') is not None:
        continue   # already patched
    extLst = blip.find(f'{{{NS_A}}}extLst')
    if extLst is None:
        extLst = etree.SubElement(blip, f'{{{NS_A}}}extLst')
    ext = etree.SubElement(extLst, f'{{{NS_A}}}ext')
    ext.set('uri', '{96DAC541-7B7A-43D3-8B79-37D633B846F1}')
    svg_blip = etree.SubElement(ext, f'{{{NS_ASVG}}}svgBlip')
    svg_blip.set(f'{{{NS_R}}}embed', svg_rId)

# Register asvg namespace so it serialises correctly
etree.register_namespace('asvg', NS_ASVG)
slide_tree.write(slide_path, xml_declaration=True, encoding='UTF-8',
                 standalone=True, pretty_print=False)

# ── Step 3: repack as PPTX ────────────────────────────────────────────────────
with zipfile.ZipFile(OUT_PPTX, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(TMP_DIR):
        for fname in files:
            fpath   = os.path.join(root, fname)
            arcname = os.path.relpath(fpath, TMP_DIR)
            z.write(fpath, arcname)

shutil.rmtree(TMP_DIR)
print(f'Saved: {OUT_PPTX}')
print('PowerPoint で開いて右クリック → 「図形に変換」で各要素を個別編集できます。')
