import xml.etree.ElementTree as ET
from typing import Dict, List

from Classes.AltoElements.ALTO import ALTO
from Classes.AltoElements.GraphicalElement import GraphicalElement
from Classes.AltoElements.TextBlocsLinesStrings import TextBlock


class TitleSection():
    def __init__(self, titleSectionET: ET.Element, ALTOs: Dict[str, ALTO]):
        self.imageid_blocks: Dict[str, List[TextBlock|GraphicalElement]] = {}
        self.titleSectionET = titleSectionET
        self.textblocsOrGraphical:List[TextBlock | GraphicalElement] = []
        ns = {'mets': 'http://www.loc.gov/METS/'}
        for elem in self.titleSectionET.findall("mets:div", namespaces=ns):
            type = elem.attrib.get('TYPE').lower()
            if not type in ['TEXTBLOCK'.lower(), "HEADLINE".lower(), "ILLUSTRATION".lower(), "PUBLISHING_STMT".lower(),"MOTTO".lower()]:
                raise Exception(
                    "not TEXTBLOCK or HEADLINE or ILLUSTRATION in title section" + "but : " + elem.attrib.get(
                        'TYPE').lower())
            order = elem.get("ORDER")
            titlearea = elem.find(".//mets:area", namespaces=ns)
            fileId = titlearea.get("FILEID")
            textblocID = titlearea.get("BEGIN")
            try:
                alto = ALTOs.get(fileId).pages[0]
                nameFile = ALTOs.get(fileId).fileNameFile
                blocTitle: TextBlock | GraphicalElement = alto.id_elements[textblocID]
                blocTitle.setOrder(order)
                if type == 'TEXTBLOCK'.lower():
                    type = "title-tb"
                blocTitle.type = type
                self.textblocsOrGraphical.append(blocTitle)
                if nameFile not in self.imageid_blocks:
                    self.imageid_blocks[nameFile] = [blocTitle]
                else:
                    self.imageid_blocks[nameFile].append(blocTitle)
            except Exception as e:
                print(e)

    def __str__(self):
        return f'{self.level} {self.heading}'
