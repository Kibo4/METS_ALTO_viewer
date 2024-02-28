from Classes.MetsElements.METS import METS
from Classes.MetsElements.TitleSection import TitleSection


def test_parsingMETS():
    mets:METS = METS("tests/LeGaulois/18800201_1-METS.xml")

    mets.parse()

    assert len(mets._fileGrp)==3
    assert len(mets.filesALTO) == 4
    assert len(mets.filesImages)==4
    assert mets.label == "Le Gaulois no. 140 01.02.1880"
    assert mets.logicalStructMap is not None
    assert mets.physicalStructMap is not None
    assert mets.logicalStructMap.attrib.get("LABEL") == "Logical Structure"
    # assert mets.titleSection.attrib.get("ID") == "DIVL4"
    assert mets.Content.attrib.get("ID") == "DIVL9"

def test_TITLESection():
    mets:METS = METS("tests/LeGaulois/18800201_1-METS.xml")

    mets.parse()

    titleSection:TitleSection = mets.titleSection
    assert titleSection.textblocsOrGraphical[0].id == "P1_TB00001"
    assert titleSection.textblocsOrGraphical[-1].id == "P1_TB00004"

def test_parsingALTO():
    mets:METS = METS("tests/LeGaulois/18800201_1-METS.xml")

    mets.parse()

    file = "18800201_1.tif"
    alto = mets._getALTOInfoOf(file)

    assert alto.fileName == "18800201_1.tif" or alto.fileNameFile == "18800201_1.tif"
    assert len(alto.pages) == 1
    assert alto.pages[0].elements[0].hpos == "198"
    assert alto.pages[0].elements[-1].hpos == "4187"
    assert len(alto.pages[0].elements[0].text_lines) == 1
    assert alto.pages[0].elements[0].text_lines[0].content == "Douzième année. DeuX'ième.Sêuie. Numéro 140"

def test_getALTOInfoOf():
    mets: METS = METS("tests/LeGaulois/18800201_1-METS.xml")
    mets.parse()
    file = "18800201_1.tif"
    text_blocks_info, pageWidth, pageHeight= mets.getInfoALTOOfImage(file)

    assert pageWidth == "5244"
    assert pageHeight == "7322"

def test_parsingMETS_ARTICLEs():
    mets:METS = METS("tests/LeGaulois/18800201_1-METS.xml")

    mets.parse()

    art = mets.articles[0]
    assert art.label == "QUESTION* DIVORCE"
    assert art.titleBlocs[0].id == "P1_TB00005"
    assert art.textBlocks[0].id == "P1_TB00006"
    assert art.imageALTOid_headingblocks["18800201_1.tif"][0].id == "P1_TB00005"
    assert art.imageALTOid_blocks["18800201_1.tif"][0].id == "P1_TB00006"

