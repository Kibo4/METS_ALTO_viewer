import xml.etree.ElementTree as ET

class GraphicalElement():
    def __init__(self, graphical_element_element:ET.Element):
        """
        ex : ID="P1_CB00001_SUB" HPOS="4194" VPOS="373" WIDTH="524" HEIGHT="244"/>
        :param graphical_element_element:
        """
        self.id = graphical_element_element.get("ID")
        self.hpos = graphical_element_element.get("HPOS")
        self.vpos = graphical_element_element.get("VPOS")
        self.width = graphical_element_element.get("WIDTH")
        self.height = graphical_element_element.get("HEIGHT")
        self.tag_refs = graphical_element_element.get("TAGREFS")
        self.order = None
        self.type = "illustration"

    def setOrder(self, order):
        self.order = order

    def to_dict(self):
        return {
            "type": self.type,
            "id": self.id,
            "hpos": self.hpos,
            "vpos": self.vpos,
            "width": self.width,
            "height": self.height,
            "order": self.order,
        }

    def __json__(self):
        return self.to_dict()