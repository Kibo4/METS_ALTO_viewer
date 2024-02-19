from typing import Dict

import xml.etree.ElementTree as ET

class METSFile():
    def __init__(self,f_xml:ET.Element):
        attributes = f_xml.attrib
        self.ID = attributes.get('ID', None)
        self.CREATED = attributes.get('CREATED', None)
        self.MIMETYPE = attributes.get('MIMETYPE', None)
        self.SEQ = attributes.get('SEQ', None)
        self.CHECKSUM = attributes.get('CHECKSUM', None)
        self.CHECKSUMTYPE = attributes.get('CHECKSUMTYPE', None)
        self.SIZE = attributes.get('SIZE', None)

        ns = {'mets': 'http://www.loc.gov/METS/'}
        self.URL = f_xml.find("mets:FLocat",namespaces=ns).attrib["{http://www.w3.org/1999/xlink}href"].replace("file://","")
