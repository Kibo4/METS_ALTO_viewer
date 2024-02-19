import os
import xml.etree.ElementTree as ET





class ALTO:
    def __init__(self, pathData):
        self.pathData = pathData
        self.elements = []  # Liste pour stocker les éléments ALTO

    def parse(self):
        tree = ET.parse(self.pathData)
        root = tree.getroot()

        # Récupérer le fileName dans la description
        description_element = root.find(".//Description")
        fileName_element = description_element.find(".//fileName")
        if fileName_element is None:
            raise ALTOParsingException("The ALTO file"+ self.pathData + "has no file name")
        self.fileName = os.path.basename(fileName_element.text)

        # Parcourir chaque élément dans la hiérarchie
        for page_element in root.findall(".//Page"):
            page = Page(page_element)
            self.elements.append(page)

        # Vous pouvez ajouter d'autres types d'éléments en fonction de votre structure ALTO


class Page:
    def __init__(self, page_element):
        self.id = page_element.get("ID")
        self.physical_img_nr = page_element.get("PHYSICAL_IMG_NR")
        self.height = page_element.get("HEIGHT")
        self.width = page_element.get("WIDTH")
        self.pc = page_element.get("PC")
        self.elements = []

        for text_block_element in page_element.findall(".//TextBlock"):
            text_block = TextBlock(text_block_element)
            self.elements.append(text_block)


class TextBlock:
    def __init__(self, text_block_element):
        self.id = text_block_element.get("ID")
        self.hpos = text_block_element.get("HPOS")
        self.vpos = text_block_element.get("VPOS")
        self.width = text_block_element.get("WIDTH")
        self.height = text_block_element.get("HEIGHT")
        self.style_refs = text_block_element.get("STYLEREFS")
        self.text_lines = []
        self.content = ""

        for text_line_element in text_block_element.findall(".//TextLine"):
            text_line = TextLine(text_line_element)
            self.text_lines.append(text_line)
            self.content += text_line.content + "\n"


class TextLine:
    def __init__(self, text_line_element):
        self.id = text_line_element.get("ID")
        self.hpos = text_line_element.get("HPOS")
        self.vpos = text_line_element.get("VPOS")
        self.width = text_line_element.get("WIDTH")
        self.height = text_line_element.get("HEIGHT")
        self.content = ""

        for element in text_line_element.iter():
            if element.tag == "String":
                string = String(element)
                self.content += string.content
            elif element.tag == "SP":
                space = SP(element)
                self.content += " "  # Ajoute un espace pour chaque élément SP


class String:
    def __init__(self, string_element):
        self.id = string_element.get("ID")
        self.hpos = string_element.get("HPOS")
        self.vpos = string_element.get("VPOS")
        self.width = string_element.get("WIDTH")
        self.height = string_element.get("HEIGHT")
        self.content = string_element.get("CONTENT")
        self.wc = string_element.get("WC")
        self.cc = string_element.get("CC")
class SP:
    def __init__(self, sp_element):
        self.id = sp_element.get("ID")
        self.hpos = sp_element.get("HPOS")
        self.vpos = sp_element.get("VPOS")
        self.width = sp_element.get("WIDTH")


class ALTOParsingException(Exception):
    def __init__(self,message):
        super().__init__(message)
