from PIL import Image

from mazeart.cli import main


def test_cli_image(tmp_path):
    src = tmp_path / "in.png"
    Image.new("L", (20, 20), 128).save(src)
    out = tmp_path / "out.png"
    code = main(["image", str(src), "--width", "8", "--height", "8",
                 "--seed", "1", "--output", str(out)])
    assert code == 0
    assert out.exists()


def test_cli_image_missing_file_prints_error(tmp_path, capsys):
    assert main(["image", str(tmp_path / "nope.png")]) == 1
    assert "Помилка" in capsys.readouterr().err
