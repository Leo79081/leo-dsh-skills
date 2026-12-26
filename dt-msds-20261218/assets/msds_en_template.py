# -*- coding: utf-8 -*-
"""东泰 HDT MSDS 英文版生成模板（A4, EC 2020/878, 东泰页眉版式）

用法:
  1. 把本文件 + 同目录的 logo.png 拷到工作目录
  2. 改: 产品数据段(SECTION 1-16 里的 kv/body/sub/grid) 与 末尾 OUT 变量
  3. 运行: python msds_en_template.py [输出路径.docx]

排版约束(不要动):
  - 版面/字体/页边距、悬挂缩进 kv()、grid() 表格、keep_together()
  - SECTION 9 前 page_break_before=True
"""
import os
import sys
try:
    import docx  # noqa: F401
except ImportError:
    sys.path.insert(0, r'C:\Users\Jerry Smith\.workbuddy\binaries\python\envs\default\Lib\site-packages')

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = 'Arial'
BODY = Pt(10)
IND = Cm(0.95)
TAB = Cm(7.8)

doc = Document()

# ---------- base style ----------
st = doc.styles['Normal']
st.font.name = FONT
st.font.size = BODY
st.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
pf = st.paragraph_format
pf.space_before = Pt(0)
pf.space_after = Pt(0)
pf.line_spacing = 1.0

# ---------- page setup ----------
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.8)
sec.right_margin = Cm(2.8)
sec.top_margin = Cm(4.6)
sec.bottom_margin = Cm(2.0)
sec.header_distance = Cm(0.9)
sec.footer_distance = Cm(1.0)
CONTENT_W = Cm(15.4)


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn('w:' + k), str(v))
    return e


def borders(tbl, edges):
    """edges: dict edge -> (sz, val) ; sz in 1/8 pt"""
    tblPr = tbl._tbl.tblPr
    for old in tblPr.findall(qn('w:tblBorders')):
        tblPr.remove(old)
    b = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        if edge in edges:
            sz = edges[edge]
            b.append(_el('w:' + edge, val='single', sz=sz, space='0', color='000000'))
        else:
            b.append(_el('w:' + edge, val='none', sz='0', space='0', color='auto'))
    tblPr.append(b)


def cell_margins(tbl, l=0.08, r=0.08, t=0.04, b=0.04):
    tblPr = tbl._tbl.tblPr
    m = OxmlElement('w:tblCellMar')
    for name, v in (('top', t), ('left', l), ('bottom', b), ('right', r)):
        m.append(_el('w:' + name, w=int(v * 567), type='dxa'))
    tblPr.append(m)


def no_table_borders(tbl):
    borders(tbl, {})


def txt(cell, text, size=9, bold=False, align=None, lines=None):
    cell.text = ''
    p = cell.paragraphs[0]
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    items = lines if lines is not None else [text]
    for i, t in enumerate(items):
        if i > 0:
            p = cell.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
        r = p.add_run(t)
        r.font.name = FONT
        r.font.size = Pt(size)
        r.bold = bold


def fix_widths(tbl, widths):
    tbl.autofit = False
    tbl._tbl.tblPr.append(_el('w:tblLayout', type='fixed'))
    for row in tbl.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = w
    for i, w in enumerate(widths):
        tbl.columns[i].width = w


# ---------- header / footer（苗总定稿信头，2026-12-18 起） ----------
LOGO_W = Cm(5.61)


def _clear_block(block):
    """清空页眉/页脚块：只留第一个空段落，删掉其余段落与表格"""
    for p in list(block.paragraphs[1:]):
        p._element.getparent().remove(p._element)
    for t in list(block.tables):
        t._element.getparent().remove(t._element)
    first = block.paragraphs[0]
    for r in list(first.runs):
        r._element.getparent().remove(r._element)
    return first


hdr = sec.header
hp = _clear_block(hdr)
hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
hp.paragraph_format.space_after = Pt(0)
hp.paragraph_format.line_spacing = 1.0
run = hp.add_run()
run.add_picture(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logo.png'), width=LOGO_W)

ftr = sec.footer
fp = _clear_block(ftr)
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.paragraph_format.space_after = Pt(0)
fp.paragraph_format.line_spacing = 1.0
r = fp.add_run('HENAN DONGTAI PHARM CO., LTD.')
r.font.name = FONT
r.font.size = Pt(8.5)
for line in ['No. 2, East Kangtai Road, Tangyin County, Anyang City, Henan Province, China',
             'www.dongtaipharm.com']:
    p = ftr.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(line)
    r.font.name = FONT
    r.font.size = Pt(8.5)

# ---------- builders ----------
def sec_head(text, before=12, pb=False):
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = pb
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = FONT
    r.font.size = Pt(10.5)


def sub(text, before=7, after=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = FONT
    r.font.size = Pt(10)


def kv(label, value, before=2, indent=0.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(0)
    base = Cm(indent) + TAB
    p.paragraph_format.left_indent = base
    p.paragraph_format.first_line_indent = -TAB
    p.paragraph_format.tab_stops.add_tab_stop(base, WD_TAB_ALIGNMENT.LEFT)
    r = p.add_run(label + '\t')
    r.font.name = FONT
    r.font.size = Pt(10)
    r2 = p.add_run(value)
    r2.font.name = FONT
    r2.font.size = Pt(10)
    return p


def body(text, before=2, indent=0.95, bold=False, size=10):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.left_indent = Cm(indent)
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.bold = bold


def lab(text, before=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.left_indent = IND
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = FONT
    r.font.size = Pt(10)


def blank(pt=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run('')
    r.font.size = Pt(pt)


def keep_together(tbl):
    n = len(tbl.rows)
    for i, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(_el('w:cantSplit', val='true'))
        if i < n - 1:
            for c in row.cells:
                for pr in c.paragraphs:
                    pr.paragraph_format.keep_with_next = True


def grid(rows, widths, head_bold=False, size=9):
    tbl = doc.add_table(rows=len(rows), cols=len(widths))
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    borders(tbl, {'top': 6, 'left': 6, 'bottom': 6, 'right': 6, 'insideH': 6, 'insideV': 6})
    cell_margins(tbl)
    fix_widths(tbl, widths)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            if isinstance(val, list):
                txt(tbl.cell(i, j), '', size=size, lines=val)
            else:
                txt(tbl.cell(i, j), val, size=size)
    keep_together(tbl)
    return tbl


# =====================================================================
# PAGE 1 TOP BAND
# =====================================================================
band = doc.add_table(rows=1, cols=4)
band.alignment = WD_TABLE_ALIGNMENT.LEFT
borders(band, {'top': 4, 'bottom': 4})
cell_margins(band, 0.05, 0.05, 0.06, 0.06)
fix_widths(band, [Cm(3.63), Cm(7.07), Cm(2.2), Cm(2.5)])
vals = ['MSDS NO.: 0342', 'Dotinurad', 'Version: 1.0', 'Nov 18th, 2026']
for i, v in enumerate(vals):
    txt(band.cell(0, i), v, size=10, bold=(i == 0))

# ---------- title ----------
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
p.paragraph_format.space_after = Pt(2)
r = p.add_run('SAFETY DATA SHEET')
r.bold = True
r.font.name = FONT
r.font.size = Pt(18)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(0)
r = p.add_run('(According to Regulation (EC) No. 2020 878 )')
r.font.name = FONT
r.font.size = Pt(10)

# =====================================================================
sec_head('SECTION 1: Identification of the substance/mixture and of the company/undertaking', before=14)

sub('1.1 Product identifiers', before=4, after=4)
kv('Product name:', 'Dotinurad', before=2)
kv('Product Number:', '0342', before=0)
kv('CAS-No.:', '1285572-51-1', before=0)

sub('1.2 Relevant identified uses of the substance or mixture and uses advised against', before=12)
kv('Identified uses:', 'Laboratory chemicals, Manufacture of', before=4)
body('substances', before=0, indent=7.8)
kv('Uses advised against:', 'No data available', before=8)

sub('1.3 Details of the supplier of the safety data sheet', before=12)
kv('Company name:', 'Henan Dongtai Pharmaceutical Co.,Ltd', before=4)
kv('Address:', 'No.2 East Kangtai Road, Tangyin County', before=0)
body('456150, Anyang City , Henan, China', before=0, indent=7.8)
kv('Telephone:', '+86-372- 6209828', before=8)
kv('Fax', '+86-372-6212598', before=0)

sub('1.4 Emergency telephone number', before=12)
kv('Emergency Phone #', '+86-372-6203272', before=4)

# =====================================================================
sec_head('SECTION 2: Hazards identification', before=16)

sub('2.1 Classification of the substance or mixture', before=6, after=4)
body('Classification according to Regulation (EC) No 2020 878', before=2, bold=True)
body('Not classified as a hazardous substance or mixture according to Regulation (EC) No 1272/2008.', before=6)
blank(4)
body('For the full text of the H-Statements mentioned in this Section, see Section 16.', before=6)

sub('2.2 Label elements', before=14)
body('Labelling according Regulation (EC) No 1272/2008', before=2, bold=True)
kv('Pictogram', 'None', before=8)
kv('Signal word', 'Not applicable', before=10)
kv('Hazard statement(s)', 'None', before=10)
kv('Precautionary statement(s)', 'None', before=10)
kv('Supplemental Hazard Statements', 'none', before=14)

sub('2.3 Other hazards', before=12)
body('This substance/mixture contains no components considered to be either persistent, '
     'bioaccumulative and toxic (PBT), or very persistent and very bioaccumulative (vPvB) '
     'at levels of 0.1% or higher.', before=4)
body('This substance is not identified as having endocrine disrupting properties in '
     'accordance with the criteria set out in Regulation (EU) 2017/2100 or Regulation (EU) 2018/605.', before=6)

# =====================================================================
sec_head('SECTION 3: Composition/information on ingredients', before=14)

sub('3.1 Substances', before=4)
kv('Synonyms', 'FYU-981; (3,5-dichloro-4-hydroxyphenyl)(1,1-dioxido-2H-1,3-benzothiazol-3-yl)methanone', before=4)
kv('Formula', 'C14H9Cl2NO4S', before=6)
kv('Molecular weight:', '358.20 g/mol', before=0)
kv('CAS-No.:', '1285572-51-1', before=0)
kv('EC-No.:', 'No data available', before=0)

blank(10)
grid([['Component', 'Classification', 'Concentration'],
      [['Dotinurad',
        '(3,5-dichloro-4-hydroxyphenyl)(1,1-dioxido-',
        'benzo[d]thiazol-3(2H)-yl)methanone'],
       'Not classified', '\u2264 100 %']],
     [Cm(9.0), Cm(4.2), Cm(2.2)])

blank(10)
body('For the full text of the H-Statements mentioned in this Section, see Section 16.', before=10)

# =====================================================================
sec_head('SECTION 4: First aid measures', before=14)

sub('4.1 Description of first aid measures', before=4)
lab('General advice', before=6)
body('Consult a physician. Show this safety data sheet to the doctor in attendance.', before=2)
lab('If inhaled', before=8)
body('If breathed in, move person into fresh air. If not breathing, give artificial respiration. '
     'Consult a physician.', before=2)
lab('In case of skin contact', before=8)
body('Wash off with soap and plenty of water. Consult a physician if irritation develops.', before=2)
lab('In case of eye contact', before=8)
body('Flush eyes with water as a precaution. Remove contact lenses if present and easy to do. '
     'Continue rinsing. Consult a physician.', before=2)
lab('If swallowed', before=8)
body('Never give anything by mouth to an unconscious person. Rinse mouth with water. Do not induce '
     'vomiting unless directed by medical personnel. Consult a physician.', before=2)

sub('4.2 Most important symptoms and effects, both acute and delayed', before=14)
body('The most important known symptoms and effects are described in the labelling (see section 2.2) '
     'and/or in section 11.', before=4)

sub('4.3 Indication of any immediate medical attention and special treatment needed', before=10)
body('Treat symptomatically. No data available', before=2)

# =====================================================================
sec_head('SECTION 5: Firefighting measures', before=14)

sub('5.1 Extinguishing media', before=4)
lab('Suitable extinguishing media', before=6)
body('Use water spray, alcohol-resistant foam, dry chemical or carbon dioxide.', before=2)
lab('Unsuitable extinguishing media', before=8)
body('For this substance/mixture no limitations of extinguishing agents are given.', before=2)

sub('5.2 Special hazards arising from the substance or mixture', before=12)
body('Carbon oxides, Nitrogen oxides (NOx), Sulfur oxides (SOx), Hydrogen chloride gas.', before=4)
body('Combustible. Heating may produce toxic fumes.', before=4)

sub('5.3 Advice for firefighters', before=10)
body('Wear self-contained breathing apparatus for firefighting if necessary. Fight fire from upwind. '
     'Cool containers with water spray until fire is extinguished.', before=4)

sub('5.4 Further information', before=10)
body('No data available.', before=2)

# =====================================================================
sec_head('SECTION 6: Accidental release measures', before=14)

sub('6.1 Personal precautions, protective equipment and emergency procedures', before=4)
body('Wear respiratory protection. Avoid dust formation. Avoid breathing vapours, mist or gas. '
     'Ensure adequate ventilation. Evacuate personnel to safe areas. Avoid breathing dust. '
     'For personal protection see section 8.', before=4)

sub('6.2 Environmental precautions', before=10)
body('Prevent further leakage or spillage if safe to do so. Do not let product enter drains. '
     'Discharge into the environment must be avoided.', before=4)

sub('6.3 Methods and materials for containment and cleaning up', before=10)
body('Pick up and arrange disposal without creating dust. Sweep up and shovel. Keep in suitable, '
     'closed containers for disposal. Wash spill area with water.', before=4)

sub('6.4 Reference to other sections', before=10)
body('For disposal see section 13.', before=2)

# =====================================================================
sec_head('SECTION 7: Handling and storage', before=14)

sub('7.1 Precautions for safe handling', before=4)
body('Avoid contact with skin and eyes. Avoid formation of dust and aerosols. Provide appropriate '
     'exhaust ventilation at places where dust is formed. Do not eat, drink or smoke in work area. '
     'Wash hands thoroughly after handling. For precautions see section 2.2.', before=4)

sub('7.2 Conditions for safe storage, including any incompatibilities', before=10)
body('Store in a cool, dry and well-ventilated place. Keep container tightly closed. Protect from '
     'light and moisture. Store away from incompatible materials (see section 10).', before=4)

sub('7.3 Specific end use(s)', before=10)
body('Apart from the uses mentioned in section 1.2 no other specific uses are stipulated', before=2)

# =====================================================================
sec_head('SECTION 8: Exposure controls/personal protection', before=14)

sub('8.1 Control parameters', before=4)
body('Components with workplace control parameters', before=2)
body('Contains no substances with occupational exposure limit values. No occupational exposure limit '
     'values are established for this substance. Use the lowest feasible exposure level (ALARA principle).', before=4)

sub('8.2 Exposure controls', before=12)
lab('Appropriate engineering controls', before=6)
body('Avoid contact with skin, eyes and clothing. Wash hands before breaks and immediately after '
     'handling the product. Use only in a chemical fume hood or well-ventilated area.', before=2)

lab('Personal protective equipment', before=10)

lab('Eye/face protection', before=8)
body('Face shield and safety glasses. Use equipment for eye protection tested and approved under '
     'appropriate government standards such as NIOSH (US) or EN 166(EU).', before=2)

lab('Skin protection', before=8)
body('Handle with gloves. Gloves must be inspected prior to use. Use proper glove removal technique '
     '(without touching glove\u2019s outer surface) to avoid skin contact with this product. Dispose of '
     'contaminated gloves after use in accordance with applicable laws and good laboratory practices. '
     'Wash and dry hands.', before=2)
body('Recommended glove material: nitrile rubber.', before=4)
body('The selected protective gloves have to satisfy the specifications of Regulation (EU) 2016/425 '
     'and the standard EN 374 derived from it.', before=4)

lab('Body Protection', before=8)
body('Complete suit protecting against chemicals. The type of protective equipment must be selected '
     'according to the concentration and amount of the dangerous substance at the specific workplace.', before=2)

lab('Respiratory protection', before=8)
body('Where risk assessment shows air-purifying respirators are appropriate use a full-face particle '
     'respirator type N100 (US) or type P3 (EN 143) respirator cartridges as a backup to engineering '
     'controls. If the respirator is the sole means of protection, use a full-face supplied air '
     'respirator. Use respirators and components tested and approved under appropriate government '
     'standards such as NIOSH (US) or CEN (EU).', before=2)

lab('Control of environmental exposure', before=8)
body('Prevent further leakage or spillage if safe to do so. Do not let product enter drains. '
     'Discharge into the environment must be avoided.', before=2)

# =====================================================================
sec_head('SECTION 9: Physical and chemical properties', before=0, pb=True)

sub('9.1 Information on basic physical and chemical properties', before=4)

props = [
    ('a) Appearance', 'Form: solid. Colour: white to pale yellowish-white crystalline powder'),
    ('b) Odour', 'No data available'),
    ('c) Odour Threshold', 'No data available'),
    ('d) pH', 'No data available'),
    ('e) Melting point/freezing point', 'No data available'),
    ('f) Initial boiling point and boiling range', 'No data available'),
    ('g) Flash point', 'No data available'),
    ('h) Evaporation rate', 'No data available'),
    ('i) Flammability (solid, gas)', 'No data available'),
    ('j) Upper/lower flammability or explosive limits', 'No data available'),
    ('k) Vapour pressure', 'No data available'),
    ('l) Vapour density', 'No data available'),
    ('m) Relative density', 'No data available'),
    ('n) Water solubility', 'Slightly soluble in water; soluble in DMSO'),
    ('o) Partition coefficient: n-octanol/water', 'log Pow: 2.9'),
    ('p) Auto-ignition temperature', 'No data available'),
    ('q) Decomposition temperature', 'No data available'),
    ('r) Viscosity', 'No data available'),
    ('s) Explosive properties', 'No data available'),
    ('t) Oxidizing properties', 'No data available'),
]
blank(6)
grid([[a, b] for a, b in props], [Cm(7.7), Cm(7.7)])

sub('9.2 Other safety information', before=12)
body('Topological polar surface area (TPSA): 83.1 \u00c5\u00b2', before=4)
body('No other data available.', before=2)

# =====================================================================
sec_head('SECTION 10: Stability and reactivity', before=14)

sub('10.1 Reactivity', before=4)
body('No specific reactivity hazards identified under normal handling conditions.', before=2)
sub('10.2 Chemical stability', before=8)
body('Stable under recommended storage conditions.', before=2)
sub('10.3 Possibility of hazardous reactions', before=8)
body('No hazardous reactions under normal conditions.', before=2)
sub('10.4 Conditions to avoid', before=8)
body('Avoid heat, sparks, open flames, direct sunlight and moisture.', before=2)
sub('10.5 Incompatible materials', before=8)
body('Strong oxidizing agents, strong acids, strong bases.', before=2)
sub('10.6 Hazardous decomposition products', before=8)
body('Hazardous decomposition products formed under fire conditions: Carbon oxides, Nitrogen oxides '
     '(NOx), Sulfur oxides (SOx), Hydrogen chloride gas.', before=2)
body('Other decomposition products: No data available. In the event of fire: see section 5.', before=4)

# =====================================================================
sec_head('SECTION 11: Toxicological information', before=14)

sub('11.1 Information on toxicological effects', before=4)

lab('Acute toxicity', before=6)
body('No acute toxicity data available.', before=2)

lab('Skin corrosion/irritation', before=10)
body('No data available', before=2)

lab('Serious eye damage/eye irritation', before=10)
body('No data available', before=2)

lab('Respiratory or skin sensitisation', before=10)
body('No data available', before=2)

lab('Germ cell mutagenicity', before=10)
body('No data available', before=2)

lab('Carcinogenicity', before=10)
body('IARC: No component of this product present at levels greater than or equal to 0.1% is '
     'identified as probable, possible or confirmed human carcinogen by IARC.', before=2)

lab('Reproductive toxicity', before=10)
body('No data available', before=2)

lab('Specific target organ toxicity - single exposure', before=10)
body('No data available', before=2)

lab('Specific target organ toxicity - repeated exposure', before=10)
body('No data available', before=2)

lab('Aspiration hazard', before=10)
body('No data available', before=2)

lab('Additional Information', before=12)
body('RTECS: Not available', before=2)
body('To the best of our knowledge, the chemical, physical, and toxicological properties have not '
     'been thoroughly investigated.', before=6)

# =====================================================================
sec_head('SECTION 12: Ecological information', before=14)

sub('12.1 Toxicity', before=4)
body('No ecotoxicity data available.', before=2)
sub('12.2 Persistence and degradability', before=8)
body('No data available', before=2)
sub('12.3 Bioaccumulative potential', before=8)
body('Partition coefficient: n-octanol/water (log Pow): 2.9', before=2)
body('Low potential for bioaccumulation (log Pow < 3).', before=2)
sub('12.4 Mobility in soil', before=8)
body('No data available', before=2)
sub('12.5 Results of PBT and vPvB assessment', before=8)
body('This substance/mixture contains no components considered to be either persistent, '
     'bioaccumulative and toxic (PBT), or very persistent and very bioaccumulative (vPvB) at '
     'levels of 0.1% or higher.', before=2)
sub('12.6 Other adverse effects', before=8)
body('No data available', before=2)

# =====================================================================
sec_head('SECTION 13: Disposal considerations', before=14)

sub('13.1 Waste treatment methods', before=4)
lab('Product', before=5)
body('Offer surplus and non-recyclable solutions to a licensed disposal company. Dissolve or mix the '
     'material with a combustible solvent and burn in a chemical incinerator equipped with an '
     'afterburner and scrubber. Waste material must be disposed of in accordance with the Directive '
     'on waste 2008/98/EC as well as other national and local regulations. Leave chemicals in '
     'original containers. No mixing with other waste. Handle uncleaned containers like the product itself.', before=2)

lab('Contaminated packaging', before=8)
body('Dispose of as unused product.', before=2)

# =====================================================================
sec_head('SECTION 14: Transport information', before=14)

sub('14.1 UN number', before=4)
body('ADR/RID: Not applicable          IMDG: Not applicable          IATA: Not applicable', before=4)

sub('14.2 UN proper shipping name', before=10)
body('ADR/RID: Not regulated as dangerous goods', before=4)
body('IMDG: Not regulated as dangerous goods', before=4)
body('IATA: Not regulated as dangerous goods', before=4)

sub('14.3 Transport hazard class(es)', before=10)
body('ADR/RID: Not applicable          IMDG: Not applicable          IATA: Not applicable', before=4)

sub('14.4 Packaging group', before=10)
body('ADR/RID: Not applicable          IMDG: Not applicable          IATA: Not applicable', before=4)

sub('14.5 Environmental hazards', before=10)
body('ADR/RID: No          IMDG Marine pollutant: No          IATA: No', before=4)

sub('14.6 Special precautions for user', before=10)
body('Not applicable. Transport in original packaging. Ensure containers are tightly sealed.', before=4)

sub('14.7 Transport in bulk according to Annex II of MARPOL 73/78 and the IBC Code', before=10)
body('Not applicable', before=4)

# =====================================================================
sec_head('SECTION 15: Regulatory information', before=14)

sub('15.1 Safety, health and environmental regulations/legislation specific for the substance or mixture', before=4)
body('This safety datasheet complies with the requirements of Regulation (EC) No. 2020/878.', before=4)
body('This substance is not classified as hazardous and is therefore not subject to authorisation or '
     'restriction under REACH Titles VII and VIII.', before=6)

sub('15.2 Chemical safety assessment', before=10)
body('For this product a chemical safety assessment was not carried out.', before=4)

# =====================================================================
sec_head('SECTION 16: Other information', before=14)

sub('Full text of H-Statements referred to under sections 2 and 3', before=4)
body('None. This substance is not classified as hazardous according to Regulation (EC) No 1272/2008.', before=4)

sub('Further information', before=12)
body('The above information is believed to be correct but does not purport to be all inclusive and '
     'shall be used only as a guide. The information in this document is based on the present state '
     'of our knowledge and is applicable to the product with regard to appropriate safety precautions. '
     'It does not represent any guarantee of the properties of the product.', before=4)

blank(14)
kv('Revision Date:', 'Nov 18th, 2026', before=0)
kv('Version:', '1.0', before=2)
kv('Prepared by:', 'Henan Dongtai Pharmaceutical Co.,Ltd', before=2)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'HDT Dotinurad MSDS.docx'
out = OUT
doc.save(out)
print('SAVED', out)
