import os
import re
import xml.etree.ElementTree as ET
from typing import List, Dict


class ALTO:
    def __init__(self, pathData):
        self.pathData = pathData
        self.pages: List[Page] = []  # Liste pour stocker les éléments ALTO
        self.fileName = None
        self.fileNameFile = None
        self.fileNameWithoutExtension = None

    def parse(self):
        tree = ET.parse(self.pathData)
        root = tree.getroot()

        # Récupérer le fileName dans la description
        description_element = root.find(".//Description")
        fileName_element = description_element.find(".//fileName")
        if fileName_element is None:
            raise ALTOParsingException("The ALTO file"+ self.pathData + "has no file name")
        self.fileName = os.path.basename(fileName_element.text)
        extension = os.path.splitext(fileName_element.text)[1]
        self.fileNameFile = self.remove_zeros_index(os.path.basename(self.pathData).removesuffix(".xml"))+extension
        self.fileNameWithoutExtension = self.fileNameFile.removesuffix(extension)



        # Parcourir chaque élément dans la hiérarchie
        for page_element in root.findall(".//Page"):
            page = Page(page_element)
            self.pages.append(page)

        # Vous pouvez ajouter d'autres types d'éléments en fonction de votre structure ALTO

    def remove_zeros_index(self,filename):
        """
        Remove the zeros index from the  filename "18800201_1-0002" to "18800201_2"
            and "18800201-0002" to "18800201_2"
        :param filename:
        :return:
        """
        parts = filename.split('-')
        if len(parts) == 2:
            begin = parts[0]
            if len(begin.split("_")) == 2:
                begin = begin.split("_")[0]
            index_part = str(int(parts[1]))

            return f"{begin}_{index_part}"
        else:
            # Si le format du fichier n'est pas correct, retournez le même nom de fichier
            return filename

class Page:
    def __init__(self, page_element:ET.Element):
        self.id = page_element.get("ID")
        self.physical_img_nr = page_element.get("PHYSICAL_IMG_NR")
        self.height = page_element.get("HEIGHT")
        self.width = page_element.get("WIDTH")
        self.pc = page_element.get("PC")
        self.elements:List[TextBlock] = []
        self.id_elements:Dict[str,TextBlock] = {}

        for text_block_element in page_element.iter():
            type = "text"
            composedBlockID = None
            if text_block_element.tag.lower() == "ComposedBlock".lower():
                type = text_block_element.get("TYPE").lower()
                text_block_elements = text_block_element.findall(".//TextBlock")
                if len(text_block_elements) != 1:
                    raise ALTOParsingException("More than 1 in composed block"+str(text_block_element))
                composedBlockID = text_block_element.get("ID")
                text_block_element = text_block_elements[0]
            elif text_block_element.tag.lower() != "textblock":
                continue
            text_block = TextBlock(text_block_element,type)
            self.elements.append(text_block)
            self.id_elements[text_block.id] = text_block
            if composedBlockID:
                self.id_elements[composedBlockID] = text_block


class TextBlock:
    def __init__(self, text_block_element:ET.Element, type:str):
        self.type = type
        self.id = text_block_element.get("ID")
        self.hpos = text_block_element.get("HPOS")
        self.vpos = text_block_element.get("VPOS")
        self.width = text_block_element.get("WIDTH")
        self.height = text_block_element.get("HEIGHT")
        self.style_refs = text_block_element.get("STYLEREFS")
        self.text_lines = []
        self.content = ""
        self.order = None

        for text_line_element in text_block_element.findall(".//TextLine"):
            text_line = TextLine(text_line_element)
            self.text_lines.append(text_line)
            self.content += text_line.content + "\n"

    def setOrder(self, order):
        self.order = order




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
