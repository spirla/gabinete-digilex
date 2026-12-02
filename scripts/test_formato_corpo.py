import xml.etree.ElementTree as ET

from gerar_docx import citation, paragraph

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def parse_paragraph(xml):
    return ET.fromstring('<root xmlns:w="' + NS["w"] + '">' + xml + "</root>")[0]


def test_body_and_internal_heading_keep_text_and_use_eight_point_after():
    for text, level in [("Trata-se de pedido.", None), ("I – RELATÓRIO", 2)]:
        node = parse_paragraph(paragraph(text, level=level))
        spacing = node.find("w:pPr/w:spacing", NS)
        assert spacing.get("{" + NS["w"] + "}after") == "160"
        assert spacing.get("{" + NS["w"] + "}line") == "276"
        assert node.find("w:pPr/w:ind", NS).get("{" + NS["w"] + "}firstLine") == "850"
        assert "".join(t.text or "" for t in node.findall(".//w:t", NS)) == text
        assert (node.find(".//w:b", NS) is not None) == (level is not None)


def test_citation_keeps_four_cm_indent_and_eight_point_after():
    node = parse_paragraph(citation("Trecho literal conferido."))
    assert node.find("w:pPr/w:spacing", NS).get("{" + NS["w"] + "}after") == "160"
    indent = node.find("w:pPr/w:ind", NS)
    assert indent.get("{" + NS["w"] + "}left") == "2268"
    assert indent.get("{" + NS["w"] + "}firstLine") == "0"
    assert "".join(t.text or "" for t in node.findall(".//w:t", NS)) == "Trecho literal conferido."

