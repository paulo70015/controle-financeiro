import os
import sys

from financeiro.infrastructure.runtime.paths import get_base_dir


def get_tray_icon_path() -> str:
    """Retorna o caminho absoluto do ícone padrão da aplicação (`static/icons/app.ico`)."""
    return os.path.join(get_base_dir(), "static", "icons", "app.ico")


def create_fallback_tray_image(size: int = 32):
    """Cria imagem PIL fallback (círculo azul com '$') caso o arquivo .ico falhe."""
    from PIL import Image, ImageDraw

    base = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(base)
    draw.ellipse([1, 1, 30, 30], fill=(29, 111, 221, 255))
    draw.text((12, 9), "$", fill=(255, 255, 255, 255))
    if size != 32:
        return base.resize((size, size), Image.LANCZOS)
    return base


def load_tray_icon_pil(fallback_size: int = 64):
    """Carrega o ícone `app.ico` em RGBA (maior resolução disponível) com fallback."""
    from PIL import Image

    ico_path = get_tray_icon_path()
    if os.path.exists(ico_path):
        try:
            with Image.open(ico_path) as img:
                if hasattr(img, "ico") and hasattr(img.ico, "sizes"):
                    maior = max(img.ico.sizes(), key=lambda s: s[0] * s[1])
                    return img.ico.getimage(maior).convert("RGBA")
                return img.convert("RGBA")
        except Exception:
            pass
    return create_fallback_tray_image(fallback_size)


def run_windows_tray(on_exit_sync, app_url="http://localhost:8080"):
    """
    Ponto de entrada mantido com o mesmo nome para compatibilidade com o app.py.
    Roteia para a implementacao correta da bandeja de acordo com o sistema operacional.
    """
    if sys.platform == "win32":
        from financeiro.infrastructure.runtime.tray_win import run_win_tray
        run_win_tray(on_exit_sync, app_url)
    else:
        from financeiro.infrastructure.runtime.tray_mac import run_mac_tray
        run_mac_tray(on_exit_sync, app_url)
