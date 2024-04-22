import os.path
from typing import Set, List, Dict, Tuple

import re
import xml.etree.ElementTree as ET

from Classes.AltoElements.ALTO import ALTO, Page
from Classes.AltoElements.GraphicalElement import GraphicalElement
from Classes.AltoElements.TextBlocsLinesStrings import TextBlock

from Classes.MetsElements.ArticleOrAd import ArticleOrAd
from Classes.MetsElements.MetsFile import METSFile
from Classes.MetsElements.TitleSection import TitleSection


class METS:
    def __init__(self, pathData):
        self.pathData = pathData
        self._fileSec = None
        self._fileGrp = None
        self.filesALTO: List[METSFile] = None
        self.filesImages: List[METSFile] = None
        self.label = None
        self.ALTOs: Dict[str, ALTO] = None  # filename ->ALTO

    def parse(self):
        data: ET.ElementTree = ET.parse(self.pathData)
        root = data.getroot()
        ns = {'mets': 'http://www.loc.gov/METS/'}

        self.label = root.get("LABEL", "No-label")
        if self.label is None:
            print("Label not found")

        # fileSec:List[ET.Element] = list(root.iterfind("mets:fileSec"))
        # tous les FileSec
        fileSec: List[ET.Element] = root.findall(".//mets:fileSec", namespaces=ns)

        if len(list(fileSec)) == 0:
            raise METSSearcherException("No fileSec section found")
        elif len(list(fileSec)) > 1:
            raise METSSearcherException("More than 1 file sec section")
        fileSec: ET.Element = fileSec.pop()
        # enfants direct de FileSec (without .//)
        fileGrps: List[ET.Element] = fileSec.findall("mets:fileGrp", namespaces=ns)
        if len(list(fileGrps)) == 0:
            raise METSSearcherException("No FileGrp section found inside the fileSec")

        self._fileGrp = fileGrps
        viewingElem: ET.Element = None
        textElem: ET.Element = None
        for fileGrp in fileGrps:
            if (fileGrp.get("ID") in ["ViewingFiles", "IMGGRP"]) :
                viewingElem = fileGrp
            if (fileGrp.get("ID") in ["TextGroup", "ALTOGRP", "GRP.1"]) or (fileGrp.get("USE") in ["ocr"]):
                textElem = fileGrp

        filesImages = []
        if viewingElem is not None:
            filesImg = viewingElem.findall("mets:file", namespaces=ns)
            for f in filesImg:
                filesImages.append(METSFile(f))

        structMap: List[ET.Element] = root.findall(".//mets:structMap", namespaces=ns)
        self.physicalStructMap: ET.Element = None
        self.logicalStructMap: ET.Element = None
        for structMapElem in structMap:
            if structMapElem.attrib.get("TYPE").lower() == "PHYSICAL".lower():
                self.physicalStructMap = structMapElem
            elif structMapElem.attrib.get("TYPE").lower() == "LOGICAL".lower():
                self.logicalStructMap = structMapElem

        filesALTOM = textElem.findall(".//mets:file", namespaces=ns)
        filesALTO: List[METSFile] = []
        for f in filesALTOM:
            filesALTO.append(METSFile(f))

        self.filesImages = filesImages
        self.filesALTO = filesALTO

        self.ALTOs = self.parseALTOs()

        self.parseLogicalStructMap(self.logicalStructMap, filesALTO)

        return self

    def _getALTOInfoOf(self, imageName):
        if self.ALTOs is None:
            self.parseALTOs()
        try :
            e = self.ALTOs[imageName]
        except KeyError:
            e = self.ALTOs[imageName.replace("T","0")]
        return e

    def parseALTOs(self):
        """
        requiere that self.parse (of the METS) has been called before
        :return:
        """
        ALTOs = {}
        for fALTO in self.filesALTO:
            relativeURL = fALTO.URL
            Url = os.path.dirname(self.pathData) + "/" + relativeURL
            alto = ALTO(Url)
            alto.parse()
            ALTOs[alto.fileName] = alto
            ALTOs[alto.fileNameFile] = alto
            ALTOs[alto.fileNameWithoutExtension] = alto
            ALTOs[fALTO.ID] = alto
            ALTOs[alto.fileNameFile.replace("T","0")] = alto
            ALTOs[alto.fileName.replace("T","0")] = alto
        return ALTOs

    def getInfoALTOOfImage(self, imageName):
        altoFILE = self._getALTOInfoOf(imageName)

        page: Page = altoFILE.pages[0]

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

    def getArticlesAndTileSectionOfImage(self, imageName):

        articles = self.articles
        textBlocs: List[TextBlock | GraphicalElement] = []
        for article in articles:
            if imageName in article.imageALTOid_blocks:
                textBlocs += article.imageALTOid_blocks[imageName]
            if imageName in article.imageALTOid_headingblocks:
                textBlocs += article.imageALTOid_headingblocks[imageName]


        if imageName in self.titleSection.imageid_blocks:
            textBlocs += self.titleSection.imageid_blocks[imageName]

        # Obtenez les informations sous forme de liste compréhensible
        text_blocks_info = []
        for text_block in textBlocs:
            text_lines_info = []
            # if isinstance(text_block, TextBlock):
            #     for text_line in text_block.text_lines:
            #         text_lines_info.append({
            #             'id': text_line.id,
            #             'hpos': text_line.hpos,
            #             'vpos': text_line.vpos,
            #             'width': text_line.width,
            #             'height': text_line.height,
            #             'content': text_line.content
            #         })
            dico = text_block.__dict__
            dico['text_lines'] = text_lines_info
            text_blocks_info.append(dico)
            # text_blocks_info.append({
            #     'id': text_block.id,
            #     'hpos': text_block.hpos,
            #     'vpos': text_block.vpos,
            #     'width': text_block.width,
            #     'content': text_block.content,
            #     'height': text_block.height,
            #     'text_lines': text_lines_info,
            #     'order': text_block.order,
            #     'type': text_block.type
            # })

        altoFILE = self._getALTOInfoOf(imageName)
        page: Page = altoFILE.pages[0]

        return text_blocks_info, page.width, page.height

    def getHighLevelArticlesAndTitleSectionOfImage(self, imageName) -> Tuple[
        List[List[TextBlock | GraphicalElement]],
            List[Tuple[List[TextBlock | GraphicalElement], List[TextBlock | GraphicalElement]]],Tuple[int, int,bool]]:

        articles = self.articles
        print("self.titleSection.imageid_blocks", self.titleSection.imageid_blocks)

        titleHEADSECTIONlist: List[List[TextBlock | GraphicalElement]] = []
        articlesHEAD_BODY: List[Tuple[List[TextBlock | GraphicalElement], List[TextBlock | GraphicalElement]]] = []



        if imageName in self.titleSection.imageid_blocks:
            titleHEADING: List[TextBlock | GraphicalElement] = self.titleSection.imageid_blocks[imageName]
            titleHEADSECTIONlist.append(titleHEADING)

        for article in articles:
            titleHEADING = []
            if imageName in article.imageALTOid_headingblocks:
                titleHEADING: List[TextBlock | GraphicalElement] = article.imageALTOid_headingblocks[imageName]
                titleHEADSECTIONlist.append(titleHEADING)
            body = []
            if imageName in article.imageALTOid_blocks:
                body: List[TextBlock | GraphicalElement] = article.imageALTOid_blocks[imageName]
            if len(titleHEADING) > 0 or len(body) > 0:
                articlesHEAD_BODY.append((titleHEADING, body, article.inSection))

        altoFILE = self._getALTOInfoOf(imageName)
        page: Page = altoFILE.pages[0]

        return titleHEADSECTIONlist, articlesHEAD_BODY, page.width, page.height

    def parseLogicalStructMap(self, logicalStructMap, filesALTO: List[METSFile]):
        ns = {'mets': 'http://www.loc.gov/METS/'}
        titleSection = logicalStructMap.find(".//mets:div[@TYPE='TITLE_SECTION']", namespaces=ns)
        if titleSection is None:
            titleSection = logicalStructMap.find(".//mets:div[@TYPE='title_section']", namespaces=ns)
        if titleSection is None:
            titleSection = logicalStructMap.find(".//mets:div[@TYPE='TITLESECTION']", namespaces=ns)

        if titleSection is None: # log warning
            print("No title section found")

        self.Content = logicalStructMap.find(".//mets:div[@TYPE='CONTENT']", namespaces=ns)
        if self.Content is None:
            self.Content = logicalStructMap.find(".//mets:div[@TYPE='content']", namespaces=ns)

        self.articles = []

        for elem in self.Content.findall("mets:div", namespaces=ns):
            if elem.attrib.get('TYPE').lower() in ['section']:
                #HEADING
                heading = elem.find("mets:div[@TYPE='HEADING']", namespaces=ns)
                if heading is not None:
                    #wrap heading inside a div
                    wrapper = ET.Element("div")
                    wrapper.append(heading)
                    artAsHead = ArticleOrAd(wrapper, self.ALTOs, "SECTION", inSection=elem.get("LABEL", "NO-LABEL"))
                    self.articles.append(artAsHead)

                for subelem in elem.findall("mets:div[@TYPE='ARTICLE']", namespaces=ns):
                    article = ArticleOrAd(subelem, self.ALTOs, subelem.attrib.get('TYPE').lower(),inSection=elem.get("LABEL","NO-LABEL"),dontModifyTitle=True)
                    self.articles.append(article)
            else:
                article = ArticleOrAd(elem, self.ALTOs, elem.attrib.get('TYPE').lower())
                self.articles.append(article)

        self.titleSection = TitleSection(titleSection, self.ALTOs)

    # if len(self.articles) == 0:
    #     raise Exception("No articles found")


class METSSearcherException(Exception):
    def __init__(self, message):
        super().__init__(message)
