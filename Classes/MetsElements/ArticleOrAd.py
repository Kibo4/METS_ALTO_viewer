import xml.etree.ElementTree as ET
from typing import List, Dict

from Classes.AltoElements.ALTO import ALTO, TextBlock
from Classes.MetsElements.MetsFile import METSFile


class ArticleConstructionError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


class ArticleOrAd():

    def __init__(self, articleXML: ET.Element, altos: Dict[str, ALTO], type:str):
        self.type = type

        ns = {'mets': 'http://www.loc.gov/METS/'}
        divs = articleXML.findall("mets:div",namespaces=ns)

        self.label = articleXML.get("LABEL")
        self.titleBlocs:List[TextBlock] = []
        self.imageid_blocks:Dict[str,List[TextBlock]] = {}
        self.textBlocks:List[TextBlock] = []
        heading = None
        body = None

        for div in divs:
            # divElem = div.find("mets:div",namespaces=ns)
            if div.attrib.get("TYPE").lower() == "HEADING".lower():
                heading = div
            if div.attrib.get("TYPE").lower() == "BODY".lower():
                body = div

        if heading:
            titleareas = heading.find("mets:div[@TYPE='TITLE']",namespaces=ns).findall(".//mets:area",namespaces=ns)
            for titlearea in titleareas:
                fileId = titlearea.get("FILEID")
                textblocID = titlearea.get("BEGIN")
                try:
                    alto = altos.get(fileId).pages[0]
                    nameFile = altos.get(fileId).fileNameFile
                    textblocTitle:TextBlock = alto.id_elements[textblocID]
                    textblocTitle.type = "title"
                    self.titleBlocs.append(textblocTitle)
                    if nameFile not in self.imageid_blocks:
                        self.imageid_blocks[nameFile] = [textblocTitle]
                    else:
                        self.imageid_blocks[nameFile].append(textblocTitle)
                except Exception as e:
                    print(e)
                    raise ArticleConstructionError("Error in ids, "+fileId+" not found in ALTO"+" or "+textblocID+" bloc id")

        if not body:
            raise ArticleConstructionError("No body of article found")
        try:
            paragraphs:List[ET.Element] = body.find("mets:div[@TYPE='BODY_CONTENT']",namespaces=ns).findall("mets:div",namespaces=ns)
        except Exception as e:
            print("WARNING, article, ", self.label, "no body content found")
            paragraphs =  []

        tables:List[ET.Element] | None = body.findall("mets:div[@TYPE='TABLE']",namespaces=ns)
        tables_flat = []
        for table in tables:
            t = table.findall("mets:div", namespaces=ns)
            tables_flat += t

        paragraphs_tables = paragraphs + tables_flat
        for paragraph in paragraphs_tables:
            order = paragraph.get("ORDER")
            type = paragraph.get("TYPE")
            assert (type.lower() == "paragraph" or type.lower() == "IMAGE".lower()
                    or  type.lower() == "CAPTION".lower()  or  type.lower() == "ADVERTISEMENT".lower() ) # in bnf files, tables content are images
            titleareas = paragraph.findall(".//mets:area", namespaces=ns)

            if len(titleareas) != 1:
                raise ArticleConstructionError("Error, found mulples areas for a given paragraph"+str(paragraph))
            titlearea = titleareas[0]
            fileId = titlearea.get("FILEID")
            textblocID = titlearea.get("BEGIN")
            nameFile = altos.get(fileId).fileNameFile
            tb = altos.get(fileId).pages[0].id_elements[textblocID]
            tb.type = type.lower()
            tb.setOrder(order)
            self.textBlocks.append(tb)
            if nameFile not in self.imageid_blocks:
                self.imageid_blocks[nameFile] = [tb]
            else:
                self.imageid_blocks[nameFile].append(tb)

