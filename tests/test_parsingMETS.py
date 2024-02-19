from Classes.MetsElements.METS import METS


def test_parsingMETS():
    mets:METS = METS("tests/mets.xml")

    mets.parse()

    assert len(mets._fileGrp)==3
    assert len(mets.filesALTO) == 4
    assert len(mets.filesImages)==4
    assert mets.label == "Le Matin no. 218 30.09.1884"


def test_parsingALTO():
    mets:METS = METS("tests/mets.xml")

    mets.parse()

    file = "18840930_1.tif"
    alto = mets._getALTOInfoOf(file)

    assert alto.fileName == "18840930_1.tif"
    assert len(alto.elements)==1
    assert alto.elements[0].elements[0].hpos == "252"
    assert alto.elements[0].elements[-1].hpos == "198"
    assert len(alto.elements[0].elements[0].text_lines) == 1
    assert alto.elements[0].elements[0].text_lines[0].content == "Première Année, N° 218"

def test_getALTOInfoOf():
    mets: METS = METS("tests/mets.xml")
    mets.parse()
    file = "18840930_1.tif"
    text_blocks_info, pageWidth, pageHeight= mets.getInfoALTOOfImage(file)

    assert pageWidth == "4236"
    assert pageHeight == "5806"


