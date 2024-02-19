import os.path
from typing import Set, List, Dict

import re
import xml.etree.ElementTree as ET

from Classes.AltoElements.ALTO import ALTO
from Classes.MetsElements.MetsFile import METSFile


class METS:
    def __init__(self,pathData):
        self.pathData = pathData
        self._fileSec = None
        self._fileGrp = None
        self.filesALTO:List[METSFile] = None
        self.filesImages:List[METSFile] = None
        self.label = None
        self.ALTOs:Dict[str,ALTO] = None # filename ->ALTO

    def parse(self):
        data: ET.ElementTree = ET.parse(self.pathData)
        root = data.getroot()
        ns = {'mets': 'http://www.loc.gov/METS/'}

        self.label = root.get("LABEL",None)
        if self.label is None:
            print("Label not found")

        # fileSec:List[ET.Element] = list(root.iterfind("mets:fileSec"))
        #tous les FileSec
        fileSec:List[ET.Element] = root.findall(".//mets:fileSec", namespaces=ns)

        if len(list(fileSec)) == 0:
            raise METSSearcherException("No fileSec section found")
        elif len(list(fileSec)) > 1:
            raise METSSearcherException("More than 1 file sec section")
        fileSec:ET.Element = fileSec.pop()
        # enfants direct de FileSec (without .//)
        fileGrps:List[ET.Element] = fileSec.findall("mets:fileGrp", namespaces=ns)
        if len(list(fileGrps)) == 0:
            raise METSSearcherException("No FileGrp section found inside the fileSec")

        self._fileGrp = fileGrps
        viewingElem:ET.Element = None
        textElem:ET.Element = None
        for fileGrp in fileGrps:
            if fileGrp.get("ID") == "ViewingFiles":
                viewingElem = fileGrp
            if fileGrp.get("ID") == "TextGroup":
                textElem = fileGrp
        filesImg = viewingElem.findall("mets:file", namespaces=ns)
        filesImages = []
        for f in filesImg:
            filesImages.append(METSFile(f))

        filesALTOM = textElem.find("mets:fileGrp",namespaces=ns).findall("mets:file", namespaces=ns)
        filesALTO = []
        for f in filesALTOM:
            filesALTO.append(METSFile(f))

        self.filesImages = filesImages
        self.filesALTO = filesALTO

        return self

    def _getALTOInfoOf(self, imageName):
        if self.ALTOs is None:
            self.parseALTOs()

        return self.ALTOs[imageName]

    def parseALTOs(self):
        self.ALTOs = {}
        for fALTO in self.filesALTO:
            relativeURL = fALTO.URL
            Url = os.path.dirname(self.pathData) +"/"+ relativeURL
            alto = ALTO(Url)
            alto.parse()
            self.ALTOs[alto.fileName] = alto

    def getInfoALTOOfImage(self, imageName):
        altoFILE = self._getALTOInfoOf(imageName)

        page = altoFILE.elements[0]

        # Obtenez les informations sous forme de liste compréhensible
        text_blocks_info = []
        for text_block in page.elements:
            text_lines_info = []
            for text_line in text_block.text_lines:
                text_lines_info.append({
                    'id': text_line.id,
                    'hpos': text_line.hpos,
                    'vpos': text_line.vpos,
                    'width': text_line.width,
                    'height': text_line.height,
                    'content': text_line.content
                })

            text_blocks_info.append({
                'id': text_block.id,
                'hpos': text_block.hpos,
                'vpos': text_block.vpos,
                'width': text_block.width,
                'content': text_block.content,
                'height': text_block.height,
                'text_lines': text_lines_info
            })
        return text_blocks_info, page.width, page.height


class METSSearcherException(Exception):
    def __init__(self,message):
        super().__init__(message)
