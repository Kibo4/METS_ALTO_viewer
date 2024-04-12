import xml.etree.ElementTree as ET

class TextBlock():
    def __init__(self, text_block_element:ET.Element, type:str):

        self.type = type
        self.id = text_block_element.get("ID")
        self.hpos = text_block_element.get("HPOS")
        self.vpos = text_block_element.get("VPOS")
        self.width = text_block_element.get("WIDTH")
        self.height = text_block_element.get("HEIGHT")
        self.style_refs = text_block_element.get("STYLEREFS")
        self.tag_refs = text_block_element.get("TAGREFS")
        self.text_lines = []
        self.content = ""
        self.order = None
        for text_line_element in text_block_element.findall(".//TextLine"):
            text_line = TextLine(text_line_element)
            self.text_lines.append(text_line)
            self.content += text_line.content + "\n"


    def to_dict(self):
        return {
            "type": self.type,
            "id": self.id,
            "hpos": self.hpos,
            "vpos": self.vpos,
            "width": self.width,
            "height": self.height,
            "style_refs": self.style_refs,
            "content": self.content,
            "order": self.order,
        }

    def __json__(self):
        return self.to_dict()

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
