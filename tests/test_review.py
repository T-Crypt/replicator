from PIL import Image

from tools import review


def test_sheet_lays_tiles_in_a_labelled_grid(tmp_path):
    tiles = []
    for i, name in enumerate(["hero", "front", "cut-x", "showcase"]):
        p = tmp_path / f"{name}.png"
        Image.new("RGB", (1440, 900), (40 * i, 80, 120)).save(p)
        tiles.append((name, p))
    out = tmp_path / "sheet.png"
    review.sheet(tiles, out, cols=3, width=640)
    img = Image.open(out)
    assert img.size == (3 * 648 + 8, 2 * (400 + 34 + 8) + 8)
    assert img.getpixel((8 + 648 + 10, 8 + 34 + 10)) == (40, 80, 120)   # second tile, inside its picture
