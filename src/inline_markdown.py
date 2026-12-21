import re

from textnode import TextNode, TextType


def is_markdown_invalid(node_split: list[str]) -> bool:
    return len(node_split) % 2 == 0


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.extend([node])
            continue

        node_split = node.text.split(delimiter)
        if is_markdown_invalid(node_split):
            raise ValueError("not a valid markdown")
        else:
            node_list = []
            for split_number in range(len(node_split)):
                if node_split[split_number] == "":
                    continue
                if split_number % 2 == 0:
                    node_list.append(TextNode(node_split[split_number], TextType.TEXT))
                else:
                    node_list.append(TextNode(node_split[split_number], text_type))
        new_nodes.extend(node_list)
    return new_nodes


def extract_markdown_images(text: str) -> list[tuple[str, str]]:
    matches = re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return matches


def extract_markdown_links(text: str) -> list[tuple[str, str]]:
    matches = re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return matches


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.extend([node])
            continue
        matches = extract_markdown_images(node.text)

        if len(matches) == 0:
            new_nodes.extend([node])
            continue

        node_list = []
        node_text = node.text
        for i, (img, img_link) in enumerate(matches):
            section = node_text.split(f"![{img}]({img_link})", maxsplit=1)

            if section[0] == "":
                node_list.append(
                    TextNode(text=img, text_type=TextType.IMAGE, url=img_link)
                )

            else:
                node_list.append(TextNode(text=section[0], text_type=TextType.TEXT))
                node_list.append(
                    TextNode(text=img, text_type=TextType.IMAGE, url=img_link)
                )
            node_text = section[1]

        if node_text != "":
            node_list.append(TextNode(text=node_text, text_type=TextType.TEXT))
        new_nodes.extend(node_list)
    return new_nodes


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.extend([node])
            continue
        matches = extract_markdown_links(node.text)

        if len(matches) == 0:
            new_nodes.extend([node])
            continue

        node_list = []
        node_text = node.text
        for i, (txt, txt_link) in enumerate(matches):
            section = node_text.split(f"[{txt}]({txt_link})", maxsplit=1)

            if section[0] == "":
                node_list.append(
                    TextNode(text=txt, text_type=TextType.LINK, url=txt_link)
                )

            else:
                node_list.append(TextNode(text=section[0], text_type=TextType.TEXT))
                node_list.append(
                    TextNode(text=txt, text_type=TextType.LINK, url=txt_link)
                )
            node_text = section[1]
        if node_text != "":
            node_list.append(TextNode(text=node_text, text_type=TextType.TEXT))
        new_nodes.extend(node_list)
    return new_nodes


def text_to_textnodes(text: str) -> list[TextNode]:
    nodes = [TextNode(text, TextType.TEXT)]
    bold_node = split_nodes_delimiter(nodes, "**", text_type=TextType.BOLD)
    italic_node = split_nodes_delimiter(bold_node, "_", text_type=TextType.ITALIC)
    code_node = split_nodes_delimiter(italic_node, "`", text_type=TextType.CODE)
    image_node = split_nodes_image(code_node)
    link_node = split_nodes_link(image_node)

    return link_node
