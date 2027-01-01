import io
import os
import sys
import webbrowser

from financeiro.infrastructure.runtime.tray import load_tray_icon_pil


def _build_mac_icon_class(base_icon_cls):
    """Cria subclasse de pystray.Icon com renderização @2x nítida na barra de menus do macOS."""
    if sys.platform != "darwin":
        return base_icon_cls

    class _RetinaMacIcon(base_icon_cls):
        def _assert_image(self):
            try:
                import AppKit
                import Foundation
                from PIL import Image

                thickness = float(self._status_bar.thickness())
                pt_size = int(thickness)
                if self._icon_image and self._icon_image.size() == (pt_size, pt_size):
                    return

                px_total = max(pt_size * 2, 44)
                px_inner = max(int(round(px_total * 0.86)), 32)
                offset = (px_total - px_inner) // 2

                canvas = Image.new("RGBA", (px_total, px_total), (0, 0, 0, 0))
                icone = self._icon.convert("RGBA").resize(
                    (px_inner, px_inner), Image.LANCZOS
                )
                canvas.paste(icone, (offset, offset), icone)

                buf = io.BytesIO()
                canvas.save(buf, format="PNG")
                raw = buf.getvalue()
                data = Foundation.NSData.dataWithBytes_length_(raw, len(raw))

                ns_img = AppKit.NSImage.alloc().initWithData_(data)
                ns_img.setSize_(Foundation.NSMakeSize(thickness, thickness))
                self._icon_image = ns_img
                self._status_item.button().setImage_(self._icon_image)
            except Exception:
                super()._assert_image()

    return _RetinaMacIcon


def run_mac_tray(on_exit_sync, app_url="http://localhost:8080"):
    try:
        import pystray
        from pystray import MenuItem as item

        def on_open(icon, menu_item):
            webbrowser.open(app_url)

        def on_exit(icon, menu_item):
            icon.stop()
            on_exit_sync()
            os._exit(0)

        menu = (
            item('Abrir no Navegador', on_open, default=True),
            item('Fechar Aplicacao', on_exit)
        )
        icon_cls = _build_mac_icon_class(pystray.Icon)
        icon = icon_cls(
            "ControleFinanceiro",
            load_tray_icon_pil(),
            "Controle Financeiro",
            menu,
        )
        icon.run()
    except Exception as e:
        print(f"Erro no tray do Mac: {e}")