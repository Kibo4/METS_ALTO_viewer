import os
import re
import xml.etree.ElementTree as ET
from typing import List, Dict

from Classes.AltoElements.GraphicalElement import GraphicalElement
from Classes.AltoElements.TextBlocsLinesStrings import TextBlock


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
        print("Parsing ALTO file: " + self.pathData)
        print("Root tag: " + root.tag)
        ns = {"alto":"http://www.loc.gov/standards/alto/ns-v3#"}
        for elem in root.iter(): # beacuase BnL have namesapce (and not BnF), remove it
            if '}' in elem.tag:
                elem.tag = elem.tag.split('}', 1)[1]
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
        self.id_elements:Dict[str,TextBlock|GraphicalElement] = {}

        printspace = page_element.find(".//PrintSpace")

        for text_block_element in printspace.iterfind("*"):
            type = "text"
            composedBlockID = None
            elemntsToAD:List[TextBlock|GraphicalElement] = []
            if text_block_element.tag.lower() == "ComposedBlock".lower():

                composedBlockID = text_block_element.get("ID")
                if "PAG" in composedBlockID:
                    type = "text"
                else:
                    type = text_block_element.get("TYPE").lower()
                componentsOfComposed = text_block_element.findall("*")
                if len(componentsOfComposed) == 0:
                    print("WARNING, ComposedBlock with no components")
                    elemntsToAD.append(TextBlock(text_block_element,type))
                for bloc in componentsOfComposed:
                    if bloc.tag.lower() not in ["TextBlock".lower(), "GraphicalElement".lower(),"illustration".lower()]:
                        raise ALTOParsingException("Error, found a non TextBlock or "
                                                   "GraphicalElement in a ComposedBlock but : "+bloc.tag)

                    if bloc.tag.lower() == "GraphicalElement".lower() or bloc.tag.lower() == "illustration".lower():
                        elemntsToAD.append(GraphicalElement(bloc))
                    else:
                        elemntsToAD.append(TextBlock(bloc,type))

            elif text_block_element.tag.lower() == "GraphicalElement".lower() or text_block_element.tag.lower() == "illustration".lower():
                elemntsToAD.append(GraphicalElement(text_block_element))
            elif text_block_element.tag.lower() == "textblock":
                elemntsToAD.append(TextBlock(text_block_element,type))
            else:
                raise ALTOParsingException("Error, found a non TextBlock or "
                                             "ComposedBlock but : "+text_block_element.tag)
            # text_block = TextBlock(text_block_element,type)
            self.elements += elemntsToAD
            for elem in elemntsToAD:
                self.id_elements[elem.id] = elem
            if composedBlockID:
                self.id_elements[composedBlockID] = elemntsToAD[0]




class ALTOParsingException(Exception):
    def __init__(self,message):
        super().__init__(message)
