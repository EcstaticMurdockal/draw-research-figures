"""Package the original open, installable Caveat, CuteNote and Nunito faces as uncompressed EOT."""
from pathlib import Path
from struct import pack, pack_into
from functools import lru_cache
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement

CUTE_DIR = Path(__file__).resolve().parent.parent/'assets'/'fonts'/'CuteNote'

@lru_cache(None)
def cute_face(bold):
    from fontTools.ttLib import TTFont
    style = 'Bold' if bold else 'Regular'
    path = CUTE_DIR/('CuteNote-'+style+'.ttf')
    if not path.is_file():
        raise FileNotFoundError(f'Missing {path}. Restore the bundled CuteNote family and its OFL.txt.')
    with TTFont(path) as font:
        if font['name'].getDebugName(1) != 'CuteNote' or font['name'].getDebugName(2) != style:
            raise ValueError(f'Unexpected font family or style at {path}')
        return str(path), frozenset(font.getBestCmap())

def as_eot(tt,data):
    # W3C EOT section 3.2. Keep full character coverage for later edits.
    os2=tt['OS/2']
    panose=tt.getTableData('OS/2')[32:42]
    nums=[getattr(os2,'ulUnicodeRange'+str(i),0) for i in range(1,5)]
    nums.extend(getattr(os2,'ulCodePageRange'+str(i),0) for i in (1,2))
    buf=bytearray(pack('<4I10sBBIHH7I16x',0,len(data),0x20001,0,panose,1,os2.fsSelection&1,
                       os2.usWeightClass,os2.fsType,0x504C,*nums,tt['head'].checkSumAdjustment))
    for num in [1,2,5,4]:
        txt=tt['name'].getDebugName(num).encode('utf-16-le')
        buf.extend(pack('<HH',0,len(txt))+txt)
    buf.extend(bytes(4))
    pack_into('<I',buf,0,len(buf)+len(data))
    return bytes(buf)+data

def embed(prs,used,resolve):
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        print('FontTools unavailable. Confirm editable fonts on the destination device.')
        return
    root=prs._element
    block=OxmlElement('p:embeddedFontLst')
    idx=0
    for family in sorted(used.intersection({'Caveat','CuteNote','Nunito'})):
        item=OxmlElement('p:embeddedFont')
        label=OxmlElement('p:font')
        label.set('typeface',family)
        item.append(label)
        for bold in (False,True):
            file=Path(resolve(family,bold))
            if file.suffix.lower()!='.ttf':continue
            with TTFont(file) as tt:
                name=tt['name'].getDebugName
                if (name(1)!=family or name(2)!=('Bold' if bold else 'Regular') or
                    'SIL Open Font License' not in (name(13) or '') or tt['OS/2'].fsType or 'fvar' in tt):continue
                blob=as_eot(tt,file.read_bytes())
            idx+=1
            part=Part(PackURI(f'/ppt/fonts/font{idx}.fntdata'),'application/x-fontdata',prs.part.package,blob)
            r=prs.part.relate_to(part,RT.FONT)
            face=OxmlElement('p:bold' if bold else 'p:regular')
            face.set(qn('r:id'),r)
            item.append(face)
        if len(item)>1:block.append(item)
    if idx:
        root.insert_element_before(block,'p:custShowLst','p:photoAlbum','p:custDataLst','p:kinsoku','p:defaultTextStyle','p:modifyVerifier','p:extLst')
        root.set('embedTrueTypeFonts','1')
        root.set('saveSubsetFonts','0')
        print('Embedded',idx,'font faces in PowerPoint.')
