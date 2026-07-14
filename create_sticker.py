from PIL import Image, ImageDraw, ImageFont
import sys
import getopt
import qrcode
import textwrap


# --- Generate QR Code ---
def generate_qr_code(
    image, data, position=(0, 0), size=(200, 200), should_save=False, save_path=""
):
    qr = qrcode.QRCode(box_size=10, border=0)
    qr.add_data(data)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_img = qr_img.resize(size).convert("RGBA")
    if should_save:
        qr_img.save(save_path)

    image.paste(qr_img, position, qr_img)  # third argument for transparency

    return


# --- Gernerate text
def generate_text(
    image,
    text,
    position,
    fontpath,
    font_size=25,
    font_color="black",
    should_save=False,
    save_path="",
):
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype(fontpath, font_size)
    except:
        font = ImageFont.load_default()
    draw.text(position, text, font=font, fill=font_color)
    if should_save:
        image.save(save_path)
    return


def help():
    help_str = """create_qr.py
generate the qr code of a link with a logo in the middle

Example usage:
    ./create_sticker.py  -u www.google.com -o test.png

Required options:
    -o / --output - output path
    -u / --url    - link for the qr code
    -i / --id     - id of the device
    -e / --email  - contact email

Optional options (hehe):
    -c / --colour - colour of the qr code (default #17365c)
    -s / --small  - produce a small verision of the sticker (i.e., only the id)
    """
    print(help_str)


if __name__ == "__main__":
    # options = defaults()
    options = {
        "colour": "black",
        "small": False,
        "id": 0,
        "url": None,
        "output": None,
        "contact": None,
    }
    opts, args = getopt.getopt(
        sys.argv[1:], "hsc:u:o:i:e:", ["picture=", "link=", "colour="]
    )

    for opt, arg in opts:
        if opt == "-h":
            help()
            sys.exit()
        elif opt == "-s":
            options["small"] = True
        elif opt in ("-c", "--colour"):
            options["colour"] = arg
        elif opt in ("-u", "--url"):
            options["url"] = arg
        elif opt in ("-e", "--email"):
            options["contact"] = arg
        elif opt in ("-i", "--id"):
            options["id"] = int(arg)
        elif opt in ("-o", "--output"):
            options["output"] = arg
        else:
            help()
            sys.exit()

    if options["id"] == 0:
        help()
        raise Exception("id option is mandatory and cannot be 0")

    if options["output"] is None:
        help()
        raise Exception("output option cannot be None")

    width, height = (591, 354) if not options["small"] else (236, 118)

    # Create a blank image with a white background
    # Mode "RGB" for color, "L" for grayscale, "RGBA" for transparency
    image = Image.new("RGB", (width, height), color="white")
    font = "resources/JetBrainsMono-MediumItalic.ttf"
    generate_text(
        image,
        f"{options['id']:04}",
        (0, 0),
        font,
        font_size=100 if options["small"] else 150,
    )

    if not options["small"]:
        if options["url"] is None:
            help()
            raise Exception("output url cannot be None for the large sticker")
        if options["contact"] is None:
            help()
            raise Exception("contact cannot be none for the large sticker")

        generate_qr_code(image, options["url"], (591 - 210, 10))
        # text_background = Image.new("RGBA", (591, 354-210), color="gray", )
        generate_text(
            image, textwrap.fill(options["contact"], 30), (5, 220), font, font_size=35
        )

    # Save the image
    image.save(options["output"])
