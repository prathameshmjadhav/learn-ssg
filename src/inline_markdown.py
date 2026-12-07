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
            raise Exception("not a valid markdown")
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
