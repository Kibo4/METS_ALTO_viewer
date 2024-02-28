from Classes.MetsElements.METS import METS
from Classes.MetsElements.TitleSection import TitleSection


def test_parsingMETS():
    mets:METS = METS("tests/LeMatin/mets.xml")

    mets.parse()

    assert len(mets._fileGrp)==3
    assert len(mets.filesALTO) == 4
    assert len(mets.filesImages)==4
    assert mets.label == "Le Matin no. 218 30.09.1884"
    assert mets.logicalStructMap is not None
    assert mets.physicalStructMap is not None
    assert mets.logicalStructMap.attrib.get("LABEL") == "Logical Structure"
    assert mets.Content.attrib.get("ID") == "DIVL13"

def test_TITLESection():
    mets:METS = METS("tests/LeMatin/mets.xml")

    mets.parse()

    titleSection:TitleSection = mets.titleSection
    assert titleSection.textblocsOrGraphical[0].id == "P1_TB00001"
    assert titleSection.textblocsOrGraphical[-1].id == "P1_TB00008"

def test_parsingALTO():
    mets:METS = METS("tests/LeMatin/mets.xml")

    mets.parse()

    file = "18840930_1.tif"
    alto = mets._getALTOInfoOf(file)

    assert alto.fileName == "18840930_1.tif"
    assert len(alto.pages) == 1
    assert alto.pages[0].elements[0].hpos == "252"
    assert alto.pages[0].elements[-1].hpos == "198"
    assert len(alto.pages[0].elements[0].text_lines) == 1
    assert alto.pages[0].elements[0].text_lines[0].content == "Première Année, N° 218"

def test_getALTOInfoOf():
    mets: METS = METS("tests/LeMatin/mets.xml")
    mets.parse()
    file = "18840930_1.tif"
    text_blocks_info, pageWidth, pageHeight= mets.getInfoALTOOfImage(file)

    assert pageWidth == "4236"
    assert pageHeight == "5806"

def test_parsingMETS_ARTICLEs():
    mets:METS = METS("tests/LeMatin/mets.xml")

    mets.parse()

    art = mets.articles[0]
    assert art.label == "SUS AU SÉNAT !"
    assert art.titleBlocs[0].id == "P1_TB00009"
    assert art.textBlocks[0].id == "P1_TB00010"
