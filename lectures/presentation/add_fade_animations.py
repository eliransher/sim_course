# -*- coding: utf-8 -*-
"""Add click-by-click Fade entrance animations to the content boxes of a deck.

Each rounded-rectangle box fades in on its own click, together with everything
that sits inside it (its text box and any small formula picture). Titles,
figures and tables stay static. Slides that already have animations are skipped.
Usage: python add_fade_animations.py deck1.pptx [deck2.pptx ...]
"""
import sys
from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
FADE_MS = 500


def inside(inner, outer, tol=12700):  # 1pt tolerance
    return (inner.left >= outer.left - tol and inner.top >= outer.top - tol and
            inner.left + inner.width <= outer.left + outer.width + tol and
            inner.top + inner.height <= outer.top + outer.height + tol)


def box_groups(slide):
    shapes = list(slide.shapes)
    boxes = [s for s in shapes if s.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE
             and s.auto_shape_type == MSO_SHAPE.ROUNDED_RECTANGLE]
    groups = []
    for b in boxes:
        members = [b] + [s for s in shapes if s is not b and s not in boxes and inside(s, b)]
        groups.append(members)
    return groups


def timing_xml(groups):
    ids = iter(range(3, 10000))
    clicks = []
    for g in groups:
        effects = []
        for k, sh in enumerate(g):
            sid = sh.shape_id
            node = "clickEffect" if k == 0 else "withEffect"
            effects.append(f'''
<p:par><p:cTn id="{next(ids)}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="{node}">
  <p:stCondLst><p:cond delay="0"/></p:stCondLst>
  <p:childTnLst>
    <p:set><p:cBhvr><p:cTn id="{next(ids)}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>
      <p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>
      <p:to><p:strVal val="visible"/></p:to></p:set>
    <p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{next(ids)}" dur="{FADE_MS}"/>
      <p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl></p:cBhvr></p:animEffect>
  </p:childTnLst></p:cTn></p:par>''')
        outer, inner = next(ids), next(ids)
        clicks.append(f'''
<p:par><p:cTn id="{outer}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>
  <p:par><p:cTn id="{inner}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{''.join(effects)}
  </p:childTnLst></p:cTn></p:par>
</p:childTnLst></p:cTn></p:par>''')
    bld = ''.join(f'<p:bldP spid="{sh.shape_id}" grpId="0"{" animBg=\"1\"" if sh.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE else ""}/>'
                  for g in groups for sh in g if sh.has_text_frame)
    return f'''<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{''.join(clicks)}
</p:childTnLst></p:cTn>
<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>
<p:bldLst>{bld}</p:bldLst></p:timing>'''


def add_timing(slide, groups):
    sld = slide._element
    timing = etree.fromstring(timing_xml(groups))
    ext = sld.find(f"{{{P}}}extLst")
    if ext is not None:
        ext.addprevious(timing)
    else:
        sld.append(timing)


for path in sys.argv[1:]:
    prs = Presentation(path)
    n_boxes = 0
    for i, slide in enumerate(prs.slides, 1):
        if slide._element.find(f"{{{P}}}timing") is not None:
            print(f"  slide {i}: already animated, skipped")
            continue
        groups = box_groups(slide)
        if groups:
            add_timing(slide, groups)
            n_boxes += len(groups)
    prs.save(path)
    print(f"{path}: {n_boxes} boxes animated")
