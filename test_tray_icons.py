"""Testes unitários dos ícones da bandeja (tray) e do pacote macOS."""

import os
import sys
from pathlib import Path

import pytest

from financeiro.infrastructure.runtime import tray
from financeiro.infrastructure.runtime.tray_mac import _build_mac_icon_class


RAIZ = Path(__file__).resolve().parent


def test_arquivos_icone_existem_e_tem_assinatura_valida():
    ico_path = RAIZ / "static" / "icons" / "app.ico"
    icns_path = RAIZ / "static" / "icons" / "app.icns"

    assert ico_path.exists()
    assert icns_path.exists()

    with ico_path.open("rb") as f:
        assert f.read(4) == b"\x00\x00\x01\x00"
    with icns_path.open("rb") as f:
        assert f.read(4) == b"icns"


def test_get_tray_icon_path_dev_e_pyinstaller(monkeypatch, tmp_path):
    assert Path(tray.get_tray_icon_path()) == RAIZ / "static" / "icons" / "app.ico"

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert Path(tray.get_tray_icon_path()) == tmp_path / "static" / "icons" / "app.ico"


def test_load_tray_icon_pil_carrega_app_ico():
    img = tray.load_tray_icon_pil()
    assert img.mode == "RGBA"
    assert img.size == (256, 256)
    # Canto transparente e borda azul preenchida no ícone do cifrão
    assert img.getpixel((0, 0))[3] == 0
    r, g, b, a = img.getpixel((60, 128))
    assert a > 200 and b > r and b > g


def test_load_tray_icon_pil_usa_fallback_quando_arquivo_ausente(monkeypatch, tmp_path):
    monkeypatch.setattr(
        tray,
        "get_tray_icon_path",
        lambda: str(tmp_path / "inexistente.ico"),
    )
    img = tray.load_tray_icon_pil(fallback_size=48)
    assert img.mode == "RGBA"
    assert img.size == (48, 48)
    assert img.getbbox() is not None


def test_create_fallback_tray_image_dimensoes():
    for sz in (32, 64):
        img = tray.create_fallback_tray_image(sz)
        assert img.mode == "RGBA"
        assert img.size == (sz, sz)
        assert img.getbbox() is not None


def test_construir_macos_configura_icone_e_assinatura():
    script = (RAIZ / "scripts" / "construir_macos.sh").read_text(encoding="utf-8")
    assert "static/icons/app.icns" in script
    assert "--icon" in script
    assert "codesign" in script


@pytest.mark.skipif(sys.platform != "darwin", reason="Teste específico para macOS")
def test_retina_mac_icon_renderiza_nsimage_2x():
    import AppKit
    import pystray

    icon_cls = _build_mac_icon_class(pystray.Icon)

    class _FakeButton:
        def __init__(self):
            self.image = None

        def setImage_(self, image):
            self.image = image

    class _FakeStatusItem:
        def __init__(self):
            self._button = _FakeButton()

        def button(self):
            return self._button

    class _FakeStatusBar:
        def thickness(self):
            return 22.0

    fake = icon_cls.__new__(icon_cls)
    fake._visible = False
    fake._icon = tray.load_tray_icon_pil()
    fake._icon_image = None
    fake._status_bar = _FakeStatusBar()
    fake._status_item = _FakeStatusItem()

    fake._assert_image()

    ns_img = fake._status_item.button().image
    assert ns_img is not None
    assert tuple(ns_img.size()) == (22.0, 22.0)
    rep = ns_img.representations()[0]
    assert rep.pixelsWide() == 44
    assert rep.pixelsHigh() == 44

    # Chamada idempotente mantém a mesma instância em cache
    fake._assert_image()
    assert fake._status_item.button().image is ns_img
