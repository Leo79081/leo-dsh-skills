# -*- coding: utf-8 -*-
"""东泰 HDT MSDS 中文版生成模板（宋体 10.5pt + 黑体标题 + Times New Roman 西文）

用法:
  1. 中文版仅在客户需要中文翻译件时使用; 英文版才是对外正式版
  2. 把本文件 + 同目录的 logo.png 拷到工作目录
  3. 改: 产品数据段 与 末尾 OUT 变量
  4. 运行: python msds_cn_template.py [输出路径.docx]
"""
import os
import sys
try:
    import docx  # noqa: F401
except ImportError:
    sys.path.insert(0, r'C:\Users\Jerry Smith\.workbuddy\binaries\python\envs\default\Lib\site-packages')

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BODY_PT = 10.5
SONG = '宋体'
HEI = '黑体'
LATIN = 'Times New Roman'
IND = Cm(0.95)
TAB = Cm(7.8)

doc = Document()

st = doc.styles['Normal']
st.font.name = LATIN
st.font.size = Pt(BODY_PT)
st.element.rPr.rFonts.set(qn('w:eastAsia'), SONG)
pf = st.paragraph_format
pf.space_before = Pt(0)
pf.space_after = Pt(0)
pf.line_spacing = 1.0

sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.8)
sec.right_margin = Cm(2.8)
sec.top_margin = Cm(4.6)
sec.bottom_margin = Cm(2.0)
sec.header_distance = Cm(0.9)
sec.footer_distance = Cm(1.0)


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn('w:' + k), str(v))
    return e


def set_font(run, latin=LATIN, cn=SONG, size=BODY_PT, bold=False):
    run.font.name = latin
    run.font.size = Pt(size)
    run.bold = bold
    rPr = run._element.get_or_add_rPr()
    rf = rPr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rPr.insert(0, rf)
    rf.set(qn('w:ascii'), latin)
    rf.set(qn('w:hAnsi'), latin)
    rf.set(qn('w:eastAsia'), cn)


def borders(tbl, edges):
    tblPr = tbl._tbl.tblPr
    for old in tblPr.findall(qn('w:tblBorders')):
        tblPr.remove(old)
    b = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        if edge in edges:
            b.append(_el('w:' + edge, val='single', sz=edges[edge], space='0', color='000000'))
        else:
            b.append(_el('w:' + edge, val='none', sz='0', space='0', color='auto'))
    tblPr.append(b)


def cell_margins(tbl, l=0.08, r=0.08, t=0.04, b=0.04):
    tblPr = tbl._tbl.tblPr
    m = OxmlElement('w:tblCellMar')
    for name, v in (('top', t), ('left', l), ('bottom', b), ('right', r)):
        m.append(_el('w:' + name, w=int(v * 567), type='dxa'))
    tblPr.append(m)


def fix_widths(tbl, widths):
    tbl.autofit = False
    tbl._tbl.tblPr.append(_el('w:tblLayout', type='fixed'))
    for row in tbl.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = w
    for i, w in enumerate(widths):
        tbl.columns[i].width = w


def txt(cell, text='', size=9, bold=False, lines=None):
    cell.text = ''
    p = cell.paragraphs[0]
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
        set_font(p.add_run(t), size=size, bold=bold)


def header():
    h = sec.header
    p = h.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logo.png'), width=Cm(5.61))
    # 页脚：苗总定稿信头公司信息三行
    f = sec.footer
    q0 = f.paragraphs[0]
    q0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q0.paragraph_format.space_after = Pt(0)
    q0.paragraph_format.line_spacing = 1.0
    set_font(q0.add_run('河南东泰制药有限公司'), size=8.5)
    for line in ['中国 河南省安阳市汤阴县康泰东路2号 456150',
                 '网址：www.dongtaipharm.com']:
        q = f.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.space_before = Pt(0)
        q.paragraph_format.space_after = Pt(0)
        q.paragraph_format.line_spacing = 1.0
        set_font(q.add_run(line), size=8.5)


def sec_head(text, before=12, pb=False):
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = pb
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    set_font(p.add_run(text), latin=HEI, cn=HEI, size=11, bold=True)


def sub(text, before=7, after=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_with_next = True
    set_font(p.add_run(text), latin=HEI, cn=HEI, size=10.5, bold=True)


def kv(label, value, before=2, indent=0.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(0)
    base = Cm(indent) + TAB
    p.paragraph_format.left_indent = base
    p.paragraph_format.first_line_indent = -TAB
    p.paragraph_format.tab_stops.add_tab_stop(base, WD_TAB_ALIGNMENT.LEFT)
    set_font(p.add_run(label + '\t'), size=10.5)
    set_font(p.add_run(value), size=10.5)
    return p


def body(text, before=2, indent=0.95, bold=False, size=10.5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.left_indent = Cm(indent)
    set_font(p.add_run(text), size=size, bold=bold)


def lab(text, before=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.left_indent = IND
    p.paragraph_format.keep_with_next = True
    set_font(p.add_run(text), size=10.5, bold=True)


def blank(pt=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.add_run('').font.size = Pt(pt)


def keep_together(tbl):
    n = len(tbl.rows)
    for i, row in enumerate(tbl.rows):
        row._tr.get_or_add_trPr().append(_el('w:cantSplit', val='true'))
        if i < n - 1:
            for c in row.cells:
                for pr in c.paragraphs:
                    pr.paragraph_format.keep_with_next = True


def grid(rows, widths, size=9, allow_split=False, repeat_header=False):
    tbl = doc.add_table(rows=len(rows), cols=len(widths))
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    borders(tbl, {'top': 6, 'left': 6, 'bottom': 6, 'right': 6, 'insideH': 6, 'insideV': 6})
    cell_margins(tbl, 0.08, 0.08, 0.12, 0.14)
    fix_widths(tbl, widths)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            if isinstance(val, list):
                txt(tbl.cell(i, j), lines=val, size=size)
            else:
                txt(tbl.cell(i, j), val, size=size)
    if allow_split:
        if repeat_header:
            trPr = tbl.rows[0]._tr.get_or_add_trPr()
            trPr.append(_el('w:tblHeader', val='true'))
    else:
        keep_together(tbl)
    return tbl


header()

# ---------------------------------------------------------------- 顶部信息条
band = doc.add_table(rows=1, cols=4)
band.alignment = WD_TABLE_ALIGNMENT.LEFT
borders(band, {'top': 4, 'bottom': 4})
cell_margins(band, 0.05, 0.05, 0.06, 0.06)
fix_widths(band, [Cm(3.63), Cm(6.25), Cm(2.2), Cm(3.32)])
for i, (v, b) in enumerate(zip(['MSDS 编号：0342', '多替诺雷（Dotinurad）', '版本：1.0', '2026年11月18日'],
                             [True, False, False, False])):
    txt(band.cell(0, i), v, size=10, bold=b)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
p.paragraph_format.space_after = Pt(2)
set_font(p.add_run('安全技术说明书'), latin=HEI, cn=HEI, size=20, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(0)
set_font(p.add_run('（依据欧盟法规 (EC) No. 2020/878 编制）'), size=10)

# ---------------------------------------------------------------- 第1节
sec_head('第1节：物质/混合物的识别及公司/企业标识', before=14)

sub('1.1 产品标识', before=4, after=4)
kv('产品名称：', '多替诺雷（Dotinurad）', before=2)
kv('产品编号：', '0342', before=0)
kv('CAS 号：', '1285572-51-1', before=0)

sub('1.2 物质/混合物的相关确定用途及建议禁止的用途', before=10)
kv('确定用途：', '实验室化学品、物质的制造', before=4)
kv('建议禁止的用途：', '无资料', before=6)

sub('1.3 安全技术说明书供应商信息', before=10)
kv('公司名称：', '河南东泰制药有限公司', before=4)
kv('地址：', '河南省安阳市汤阴县康泰东路2号', before=0)
body('456150，中国', before=0, indent=7.8)
kv('电话：', '+86-372-6209828', before=6)
kv('传真：', '+86-372-6212598', before=0)

sub('1.4 应急电话', before=10)
kv('应急电话：', '+86-372-6203272', before=4)

# ---------------------------------------------------------------- 第2节
sec_head('第2节：危险性标识', before=16)

sub('2.1 物质或混合物的分类', before=6, after=4)
body('依据法规 (EC) No 2020/878 的分类', before=2, bold=True)
body('根据法规 (EC) No 1272/2008，本品未被分类为危险物质或混合物。', before=6)
body('本节所引用 H 语句的全文见第 16 节。', before=6)

sub('2.2 标签要素', before=14)
body('依据法规 (EC) No 1272/2008 的标签', before=2, bold=True)
kv('象形图：', '无', before=8)
kv('信号词：', '不适用', before=7)
kv('危险说明：', '无', before=7)
kv('防范说明：', '无', before=7)
kv('补充危险说明：', '无', before=10)

sub('2.3 其他危害', before=12)
body('本品中不含浓度不低于 0.1% 且被认定为持久性、生物累积性和毒性（PBT）物质，或高持久性和高生物累积性（vPvB）物质的组分。', before=4)
body('根据法规 (EU) 2017/2100 或 (EU) 2018/605 规定的标准，本品不具有内分泌干扰特性。', before=6)

# ---------------------------------------------------------------- 第3节
sec_head('第3节：成分/组成信息', before=14)

sub('3.1 物质', before=4)
kv('同义词：', 'FYU-981；(3,5-二氯-4-羟基苯基)(1,1-二氧代-3(2H)-苯并噻唑基)甲酮', before=4)
kv('分子式：', 'C14H9Cl2NO4S', before=6)
kv('分子量：', '358.20 g/mol', before=0)
kv('CAS 号：', '1285572-51-1', before=0)
kv('EC 号：', '无资料', before=0)

blank(10)
grid([['组分', '分类', '浓度'],
      [['多替诺雷（Dotinurad）',
        '(3,5-二氯-4-羟基苯基)(1,1-二氧代-3(2H)-苯并噻唑基)甲酮'],
       '未分类', '≤ 100 %']],
     [Cm(9.0), Cm(4.2), Cm(2.2)])

blank(10)
body('本节所引用 H 语句的全文见第 16 节。', before=10)

# ---------------------------------------------------------------- 第4节
sec_head('第4节：急救措施', before=14)

sub('4.1 急救措施描述', before=4)
lab('一般建议', before=6)
body('请咨询医生。向接诊医生出示本安全技术说明书。', before=2)
lab('吸入', before=8)
body('如吸入，将患者移至空气新鲜处。如停止呼吸，进行人工呼吸。请咨询医生。', before=2)
lab('皮肤接触', before=8)
body('用肥皂和大量清水冲洗。如出现刺激症状，请咨询医生。', before=2)
lab('眼睛接触', before=8)
body('作为预防措施，用水冲洗眼睛。如佩戴隐形眼镜且易于取出，请取出后继续冲洗。请咨询医生。', before=2)
lab('食入', before=8)
body('切勿给失去知觉者喂食任何东西。用水漱口。除非经医务人员指示，请勿催吐。请咨询医生。', before=2)

sub('4.2 最重要的症状和影响，包括急性和迟发效应', before=14)
body('最重要的已知症状和影响已在标签（见第 2.2 节）和/或第 11 节中描述。', before=4)

sub('4.3 需要立即就医和特殊治疗的指征', before=10)
body('对症治疗。无资料。', before=2)

# ---------------------------------------------------------------- 第5节
sec_head('第5节：消防措施', before=14)

sub('5.1 灭火介质', before=4)
lab('适用的灭火介质', before=6)
body('使用喷水、抗醇泡沫、干粉或二氧化碳灭火。', before=2)
lab('不适用的灭火介质', before=8)
body('对本物质/混合物未给出灭火剂的限制。', before=2)

sub('5.2 由物质或混合物引起的特殊危害', before=12)
body('碳氧化物、氮氧化物（NOx）、硫氧化物（SOx）、氯化氢气体。', before=4)
body('可燃。加热可能产生有毒烟雾。', before=4)

sub('5.3 对消防人员的建议', before=10)
body('如有必要，佩戴自给式呼吸器灭火。从上风向灭火。用水喷雾冷却容器直至火灾扑灭。', before=4)

sub('5.4 补充信息', before=10)
body('无资料。', before=2)

# ---------------------------------------------------------------- 第6节
sec_head('第6节：泄漏应急处理', before=14)

sub('6.1 个体防护、防护设备和应急程序', before=4)
body('佩戴呼吸防护装置。避免产生粉尘。避免吸入蒸气、雾或气体。确保充分通风。将人员疏散至安全区域。避免吸入粉尘。个体防护见第 8 节。', before=4)

sub('6.2 环境预防措施', before=10)
body('如安全可行，防止进一步泄漏或溢出。不要让产品进入下水道。必须避免排放到环境中。', before=4)

sub('6.3 围堵和清理的方法与材料', before=10)
body('在不产生粉尘的情况下收集并妥善处置。清扫并铲起。置于合适的密闭容器中待处置。用水冲洗泄漏区域。', before=4)

sub('6.4 参照其他章节', before=10)
body('废弃处置见第 13 节。', before=2)

# ---------------------------------------------------------------- 第7节
sec_head('第7节：操作处置与储存', before=14)

sub('7.1 安全操作注意事项', before=4)
body('避免接触皮肤和眼睛。避免形成粉尘和气溶胶。在产生粉尘的场所提供适当的排气通风。工作场所内不得饮食、吸烟。操作后彻底洗手。注意事项见第 2.2 节。', before=4)

sub('7.2 安全储存的条件，包括任何不相容性', before=10)
body('储存于阴凉、干燥、通风良好的场所。保持容器密闭。避光、防潮。远离不相容物质存放（见第 10 节）。', before=4)

sub('7.3 特定最终用途', before=10)
body('除第 1.2 节所述的用途外，未规定其他特定用途。', before=2)

# ---------------------------------------------------------------- 第8节
sec_head('第8节：接触控制/个体防护', before=14)

sub('8.1 控制参数', before=4)
body('具有工作场所控制参数的组分', before=2)
body('本品不含具有职业接触限值的物质，未制定职业接触限值。应采用可行的最低接触水平（ALARA 原则）。', before=4)

sub('8.2 接触控制', before=12)
lab('适当的工程控制', before=6)
body('避免接触皮肤、眼睛和衣物。工作间歇前及操作结束后立即洗手。仅在化学通风橱或通风良好的区域使用。', before=2)

lab('个体防护装备', before=10)

lab('眼/面部防护', before=8)
body('面屏和安全眼镜。使用经相应政府标准（如 NIOSH（美国）或 EN 166（欧盟））测试并批准的护眼设备。', before=2)

lab('皮肤防护', before=8)
body('戴手套操作。手套使用前应进行检查。采用正确的脱手套方法（不接触手套外表面）以避免皮肤接触本品。使用后按适用法律和良好实验室规范处置污染的手套。洗手并擦干。', before=2)
body('推荐的手套材料：丁腈橡胶。', before=4)
body('所选防护手套须符合法规 (EU) 2016/425 及其衍生的 EN 374 标准。', before=4)

lab('身体防护', before=8)
body('全身防化服。防护装备的类型必须根据现场危险物质的浓度和数量进行选择。', before=2)

lab('呼吸防护', before=8)
body('如风险评估表明适合使用空气净化式呼吸器，应在工程控制的基础上备用全面罩式 N100（美国）或 P3（EN 143）滤毒盒呼吸器。如呼吸器是唯一的防护手段，请使用全面罩式供气呼吸器。使用经相应政府标准（如 NIOSH（美国）或 CEN（欧盟））测试并批准的呼吸器及部件。', before=2)

lab('环境接触控制', before=8)
body('如安全可行，防止进一步泄漏或溢出。不要让产品进入下水道。必须避免排放到环境中。', before=2)

# ---------------------------------------------------------------- 第9节
sec_head('第9节：理化特性', before=14)

sub('9.1 基本理化特性信息', before=4)

props = [
    ('a) 外观', '形态：固体。颜色：白色至类白色结晶性粉末'),
    ('b) 气味', '无资料'),
    ('c) 气味阈值', '无资料'),
    ('d) pH 值', '无资料'),
    ('e) 熔点/凝固点', '无资料'),
    ('f) 初沸点和沸程', '无资料'),
    ('g) 闪点', '无资料'),
    ('h) 蒸发速率', '无资料'),
    ('i) 可燃性（固体、气体）', '无资料'),
    ('j) 上下爆炸极限或可燃极限', '无资料'),
    ('k) 蒸气压', '无资料'),
    ('l) 蒸气密度', '无资料'),
    ('m) 相对密度', '无资料'),
    ('n) 水溶性', '微溶于水；可溶于 DMSO'),
    ('o) 分配系数：正辛醇/水', 'log Pow：2.9'),
    ('p) 自燃温度', '无资料'),
    ('q) 分解温度', '无资料'),
    ('r) 黏度', '无资料'),
    ('s) 爆炸特性', '无资料'),
    ('t) 氧化特性', '无资料'),
]
grid([[a, b] for a, b in props], [Cm(7.7), Cm(7.7)], allow_split=True)

sub('9.2 其他安全信息', before=12)
body('拓扑极性表面积（TPSA）：83.1 Å²', before=4)
body('无其他资料。', before=2)

# ---------------------------------------------------------------- 第10节
sec_head('第10节：稳定性和反应性', before=14)

sub('10.1 反应性', before=4)
body('在正常操作条件下，未发现特定的反应危险性。', before=2)
sub('10.2 化学稳定性', before=8)
body('在推荐的储存条件下稳定。', before=2)
sub('10.3 危险反应的可能性', before=8)
body('在正常条件下不会发生危险反应。', before=2)
sub('10.4 应避免的条件', before=8)
body('避免受热、火花、明火、阳光直射和潮湿。', before=2)
sub('10.5 不相容的物质', before=8)
body('强氧化剂、强酸、强碱。', before=2)
sub('10.6 危险的分解产物', before=8)
body('火灾条件下形成的危险分解产物：碳氧化物、氮氧化物（NOx）、硫氧化物（SOx）、氯化氢气体。', before=2)
body('其他分解产物：无资料。发生火灾时：见第 5 节。', before=4)

# ---------------------------------------------------------------- 第11节
sec_head('第11节：毒理学信息', before=14)

sub('11.1 毒理学效应信息', before=4)

lab('急性毒性', before=6)
body('无急性毒性资料。', before=2)
lab('皮肤腐蚀/刺激', before=10)
body('无资料。', before=2)
lab('严重眼损伤/眼刺激', before=10)
body('无资料。', before=2)
lab('呼吸道或皮肤致敏', before=10)
body('无资料。', before=2)
lab('生殖细胞致突变性', before=10)
body('无资料。', before=2)
lab('致癌性', before=10)
body('IARC：本品中没有任何组分在浓度不低于 0.1% 时被 IARC 认定为可能、很可能或确认的人类致癌物。', before=2)
lab('生殖毒性', before=10)
body('无资料。', before=2)
lab('特异性靶器官毒性（一次接触）', before=10)
body('无资料。', before=2)
lab('特异性靶器官毒性（反复接触）', before=10)
body('无资料。', before=2)
lab('吸入危害', before=10)
body('无资料。', before=2)

sub('补充信息', before=12)
body('RTECS：无资料', before=2)
body('据我们所知，本品的化学、物理和毒理学特性尚未得到充分研究。', before=6)

# ---------------------------------------------------------------- 第12节
sec_head('第12节：生态学信息', before=14)

sub('12.1 毒性', before=4)
body('无生态毒性资料。', before=2)
sub('12.2 持久性和降解性', before=8)
body('无资料。', before=2)
sub('12.3 生物累积潜力', before=8)
body('分配系数：正辛醇/水（log Pow）：2.9', before=2)
body('生物累积潜力低（log Pow < 3）。', before=2)
sub('12.4 土壤中迁移性', before=8)
body('无资料。', before=2)
sub('12.5 PBT 和 vPvB 评估结果', before=8)
body('本品中不含浓度不低于 0.1% 且被认定为持久性、生物累积性和毒性（PBT）物质，或高持久性和高生物累积性（vPvB）物质的组分。', before=2)
sub('12.6 其他不良效应', before=8)
body('无资料。', before=2)

# ---------------------------------------------------------------- 第13节
sec_head('第13节：废弃处置', before=14)

sub('13.1 废弃物处理方法', before=4)
lab('产品', before=5)
body('将剩余物及不可回收的溶液交由持证处置公司处理。将本品溶解或与可燃溶剂混合后，在配备后燃器和洗涤器的化学焚烧炉中焚烧。废弃物应依据废弃物指令 2008/98/EC 及其他国家、地方法规处置。化学品应保留在原容器中，不得与其他废弃物混合。未清洗的容器应按与产品本身相同的方式处理。', before=2)
lab('受污染的包装', before=8)
body('按未使用的产品处置。', before=2)

# ---------------------------------------------------------------- 第14节
sec_head('第14节：运输信息', before=14)

sub('14.1 UN 编号', before=4)
body('ADR/RID：不适用　　IMDG：不适用　　IATA：不适用', before=4)
sub('14.2 UN 正确运输名称', before=10)
body('ADR/RID：非危险货物', before=4)
body('IMDG：非危险货物', before=4)
body('IATA：非危险货物', before=4)
sub('14.3 运输危险类别', before=10)
body('ADR/RID：不适用　　IMDG：不适用　　IATA：不适用', before=4)
sub('14.4 包装类别', before=10)
body('ADR/RID：不适用　　IMDG：不适用　　IATA：不适用', before=4)
sub('14.5 环境危害', before=10)
body('ADR/RID：否　　IMDG 海洋污染物：否　　IATA：否', before=4)
sub('14.6 对使用者的特殊预防措施', before=10)
body('不适用。使用原包装运输，确保容器密封严密。', before=4)
sub('14.7 按 MARPOL 73/78 附录 II 及 IBC 规则进行的散装运输', before=10)
body('不适用。', before=4)

# ---------------------------------------------------------------- 第15节
sec_head('第15节：法规信息', before=14)

sub('15.1 针对物质或混合物的安全、健康和环境法规/立法', before=4)
body('本安全技术说明书符合法规 (EC) No. 2020/878 的要求。', before=4)
body('本品未被分类为危险物质，因此不受 REACH 法规第七篇和第八篇下的授权或限制约束。', before=6)

sub('15.2 化学安全评估', before=10)
body('未对本产品进行化学安全评估。', before=4)

# ---------------------------------------------------------------- 第16节
sec_head('第16节：其他信息', before=14)

sub('第 2 节和第 3 节所引用 H 语句的全文', before=4)
body('无。根据法规 (EC) No 1272/2008，本品未被分类为危险物质。', before=4)

sub('补充信息', before=12)
body('以上信息被认为是正确的，但并不声称包罗万象，仅可作为指导使用。本文件中的信息基于我们目前的知识状况，适用于采取适当安全预防措施的产品，不构成对产品任何特性的保证。', before=4)

blank(14)
kv('修订日期：', '2026年11月18日', before=0)
kv('版本：', '1.0', before=2)
kv('编制单位：', '河南东泰制药有限公司', before=2)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'HDT 多替诺雷 MSDS 中文版.docx'
out = OUT
doc.save(out)
print('SAVED', out)
