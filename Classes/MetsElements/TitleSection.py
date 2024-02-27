import xml.etree.ElementTree as ET
from typing import Dict, List

from Classes.AltoElements.ALTO import TextBlock, ALTO


class TitleSection():
    def __init__(self, titleSectionET:ET.Element, ALTOs:Dict[str,ALTO]):
        self.imageid_blocks:Dict[str,List[TextBlock]] = {}
        self.titleSectionET = titleSectionET
        self.textblocs = []
        ns = {'mets': 'http://www.loc.gov/METS/'}
        for elem in self.titleSectionET.findall("mets:div", namespaces=ns):
            if not elem.attrib.get('TYPE').lower() in ['TEXTBLOCK'.lower(), "HEADLINE".lower()]:
                print("not TEXTBLOCK or HEADLINE in tile section but : ", elem.attrib.get('TYPE').lower())
                raise Exception("not TEXTBLOCK or HEADLINE in title section")
            order = elem.get("ORDER")
            titlearea = elem.find(".//mets:area", namespaces=ns)
            fileId = titlearea.get("FILEID")
            textblocID = titlearea.get("BEGIN")
            try:
                alto = ALTOs.get(fileId).pages[0]
                nameFile = ALTOs.get(fileId).fileNameFile
                textblocTitle: TextBlock = alto.id_elements[textblocID]
                textblocTitle.setOrder(order)
                textblocTitle.type = "title-tb"
                self.textblocs.append(textblocTitle)
                if nameFile not in self.imageid_blocks:
                    self.imageid_blocks[nameFile] = [textblocTitle]
                else:
                    self.imageid_blocks[nameFile].append(textblocTitle)
            except Exception as e:
                print(e)
    def __str__(self):
        return f'{self.level} {self.heading}'