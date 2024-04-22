import warnings
import xml.etree.ElementTree as ET
from typing import List, Dict

from Classes.AltoElements.ALTO import ALTO
from Classes.AltoElements.GraphicalElement import GraphicalElement
from Classes.AltoElements.TextBlocsLinesStrings import TextBlock
from Classes.MetsElements.MetsFile import METSFile


class ArticleConstructionError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

import xml.etree.ElementTree as ET


class ArticleOrAd():

    def __init__(self, articleXML: ET.Element, altos: Dict[str, ALTO], type: str, inSection=None, dontModifyTitle=False):
        self.dontModifyTitle = dontModifyTitle
        self.inSection = inSection
        self.type = type
        ns = {'mets': 'http://www.loc.gov/METS/'}
        divs = articleXML.findall("mets:div",namespaces=ns)

        self.label = articleXML.get("LABEL","NO-LABEL")
        if self.label.lower() == "publicité":
            self.type = "ADVERTISEMENT"
        self.titleBlocs:List[TextBlock] = []
        self.imageALTOid_headingblocks:Dict[str,List[TextBlock | GraphicalElement]] = {}
        self.textBlocks:List[TextBlock] = []
        self.imageALTOid_blocks:Dict[str,List[TextBlock | GraphicalElement]] = {}
        heading = None
        body = None

        for div in divs:
            # divElem = div.find("mets:div",namespaces=ns)
            if div.attrib.get("TYPE").lower() == "HEADING".lower():
                heading = div
            if div.attrib.get("TYPE").lower() == "BODY".lower():
                body = div

        if heading:
            elemsInHeading = heading.findall("mets:div",namespaces=ns)
            for element in elemsInHeading:
                titleareas = element.findall(".//mets:area", namespaces=ns)
                # possible classes for title areas
                if element.get("TYPE").lower() not in ["TITLE".lower(), "OVERLINE".lower(),"TEXT".lower(),"AUTHOR".lower(),
                                                       "SUBTITLE".lower(), "ILLUSTRATEDTEXT".lower()]:

                    raise ArticleConstructionError(
                        "Error, found a title area with a type different from 'TITLE' or 'OVERLINE','TExT' or 'author' but : " + element.get(
                            "TYPE")+ " in article " + self.label)

                type = element.get("TYPE").lower()
                tagref = element.get("TAGREFS")
                if type == "TITLE".lower() :
                    type = "title-article"
                if type == "TEXT".lower():  # in bnL files, the type is "TEXT" and not "TITLE" for subtitle
                    type = "subtitle-article"
                if type == "SUBTITLE".lower():
                    type = "subtitle-article"

                if type=="title-article" and inSection is not None and not self.dontModifyTitle:
                    type = "title-section"
                for titlearea in titleareas:
                    fileId = titlearea.get("FILEID")
                    textblocID = titlearea.get("BEGIN")
                    try:
                        alto = altos.get(fileId).pages[0]
                        nameFile = altos.get(fileId).fileNameFile
                        textblocTitle:TextBlock = alto.id_elements[textblocID]
                        tagref = textblocTitle.tag_refs
                        if tagref is not None and tagref.lower() == "TAG_AUTHOR".lower():
                            type = "author-article"
                        textblocTitle.type = type
                        # if the attribute order is present, set it
                        order = element.get("ORDER")
                        if order:
                            textblocTitle.setOrder(order)
                        self.titleBlocs.append(textblocTitle)
                        if nameFile not in self.imageALTOid_headingblocks:
                            self.imageALTOid_headingblocks[nameFile] = [textblocTitle]
                        else:
                            self.imageALTOid_headingblocks[nameFile].append(textblocTitle)
                    except Exception as e:
                        print(e)
                        raise ArticleConstructionError("Error in ids, "+fileId+" not found in ALTO"+" or "+textblocID+" bloc id")

        if not body:
            if self.type != "SECTION":
                raise ArticleConstructionError("No body of article found, article"+self.label+"  type "+self.type)
            else:
                return
        try:
            paragraphs:List[ET.Element] = body.find("mets:div[@TYPE='BODY_CONTENT']",namespaces=ns).findall("mets:div",namespaces=ns)
        except Exception as e:
            print("WARNING, article, ", self.label, "no body_content found, using directly the body")
            paragraphs =  body.findall("mets:div",namespaces=ns)

        tables:List[ET.Element] | None = body.findall("mets:div[@TYPE='TABLE']",namespaces=ns)
        tables_flat = []
        for table in tables:
            t = table.findall("mets:div", namespaces=ns)
            for t2 in t:
                t2.set("ORDER",  table.get("ORDER"))
            tables_flat += t

        paragraphs_tables = [("paragraph",paragraphs) , ("table",tables_flat)]
        for typeHL,liste in paragraphs_tables:
            for paragraph in liste:
                order = paragraph.get("ORDER")
                type =  typeHL.lower() if typeHL.lower()=="table" else paragraph.get("TYPE")
                assert (type.lower() == "paragraph" or type.lower() == "table".lower()
                        or  type.lower() == "CAPTION".lower()  or  type.lower() == "ADVERTISEMENT".lower() or
                        type.lower() == "INSIDEHEADING".lower() or type.lower() == "ILLUSTRATION".lower()
                        ),"Error, type"+str(type) # in bnf files, tables content are images
                # warning : type can be changed as author-article just after


                titleareas = paragraph.findall(".//mets:area", namespaces=ns)
                titleareasFilter = [ta for ta in titleareas if "ALTO" in ta.get("FILEID") or "ocr" in ta.get("FILEID")] # ocr for 216

                if len(titleareasFilter) > 1:
                    warnings.warn("Warning, found mulples areas for a given paragraph"+str(paragraph.get("ID")+"probable error in order"))
                    # take the one containing "ALTO" in the fileID content
                    print([ta.get("FILEID") for ta in titleareas])
                elif len(titleareasFilter) == 0:
                    # warnings.warn("Warning, found no area containing 'ALTO' in the fileID content; taking the last one")
                    raise ArticleConstructionError("Error, found no area containing 'ALTO' in the fileID content")

                for titlearea in titleareasFilter:
                    fileId = titlearea.get("FILEID")
                    textblocID = titlearea.get("BEGIN")
                    nameFile = altos.get(fileId).fileNameFile
                    tb = altos.get(fileId).pages[0].id_elements[textblocID]
                    tagref = tb.tag_refs
                    if tagref is not None and tagref.lower() == "TAG_AUTHOR".lower():
                        type = "author-article"
                        print("AUTHOR found", self.label, " : ", type)
                    tb.type = type.lower()
                    tb.setOrder(order)
                    self.textBlocks.append(tb)
                    if nameFile not in self.imageALTOid_blocks:
                        self.imageALTOid_blocks[nameFile] = [tb]
                    else:
                        self.imageALTOid_blocks[nameFile].append(tb)

    def to_dict(self):
        return {
            "type": self.type,
            "label": self.label,
            "titleBlocs": [tb.to_dict() for tb in self.titleBlocs],
            "textBlocks": [tb.to_dict() for tb in self.textBlocks],
            "inSection": self.inSection
        }