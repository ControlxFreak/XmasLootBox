import os
from base64 import b64decode
from io import BytesIO
from typing import Dict, Tuple

from PIL import Image
from PIL.Image import Image as ImgType

from .constants import ASSET_DIR

def generate_dalle_art(
    openai_client,
    description: str,
    img_file: str,
    hd: bool = False,
) -> Tuple[Image.Image, str]:
    """Generate an image using OpenAI's image generation API."""

    response = openai_client.images.generate(
        model="gpt-image-2.6-sunburst",
        prompt=description,
        size="1024x1024",
        quality="high" if hd else "medium",
        output_format="png",
        n=1,
    )

    # GPT Image models return base64 image data by default
    imgbytes = b64decode(response.data[0].b64_json)

    with open(img_file, mode="wb") as png:
        png.write(imgbytes)

    img = Image.open(BytesIO(imgbytes))

    # GPT Image models do not provide DALL-E's revised_prompt
    revised_prompt = description

    return img, revised_prompt


def generate_example_art(
    unq_img_dir: str
) -> ImgType:
    """Just generate some example artwork for testing."""
    # Load the example images
    image = Image.open(os.path.join(ASSET_DIR, f"example/1.png"))
    image.save(unq_img_dir)
    return image


def generate_dalle_description(attributes: Dict[str, str]) -> str:
    """Generate the dalle description from the attributes."""
    # ======================================== #
    # Begin with the age
    s = ""
    if attributes["age"] is not None:
        s += "a "
        s += attributes["age"]
        s += " "

    # ======================================== #
    # Add the subject
    s += attributes["subject"].lower()

    # ======================================== #
    # Add the personal features
    has_eyes = False
    if attributes["eyes"] != "sunglasses":
        has_eyes = True
        s += " with "
        s += attributes["eyes"]
        s += " eyes "

    # ======================================== #
    # Add the accessories
    has_hat = False
    if attributes["hat"] is not None:
        has_hat = True
        s += "wearing a "
        s += attributes["hat"]
        s += " "

    has_sweater = False
    if attributes["sweater"] is not None:
        has_sweater = True
        if has_hat:
            s += ", "
        else:
            s += "wearing a "

        s += attributes["sweater"]
        s += " Christmas sweater "

    if not has_eyes:
        # This means we must be wearing sunglasses
        # so this should be considered an accessory rather than a feature
        if has_hat or has_sweater:
            s += ", "
        else:
            s += "wearing "

        s += attributes["eyes"]
        s += " "

    if attributes["scarf"] is not None:
        if has_hat or has_sweater or not has_eyes:
            s += "and a "
        else:
            s += "wearing a "

        s += attributes["scarf"]
        s += " scarf "

    # ======================================== #
    # Add the background
    s += "in a "
    s += attributes["background"]
    s += " background, "

    # ======================================== #
    # Add the style
    s += "drawn in a "
    s += attributes["style"]
    s += " style"

    return s


def generate_erc721_metadata(
    attributes: Dict[str, str], description: str
) -> Dict[str, str]:
    """Generate a dictionary that complies with the ERC721 metadata standard."""
    metadata = {
        "name": "Xmas Lootbox Reward # {0}",
        "description": description,
        "image": "<UPDATE WITH IPFS CID>",
    }

    # Reformat the attributes into ERC721 compliance
    fmt_attributes = [
        {
            "trait_type": key,
            "value": value,
        }
        for key, value in attributes.items()
        if value is not None
    ]

    # Append this to the metadata dictionary and return
    metadata["attributes"] = fmt_attributes

    return metadata
