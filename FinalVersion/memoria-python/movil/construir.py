"""Compila una app del celular con Flet.

    python movil/construir.py paciente apk     -> APK para Android
    python movil/construir.py cuidador apk
    python movil/construir.py paciente ipa     -> iPhone (requiere una Mac)
    python movil/construir.py paciente apk --demo   -> APK en modo demostración (datos de ejemplo
                                                       guardados en el celular, sin servidor)

`flet build` solo empaqueta la carpeta de la app, así que antes de compilar se copian ahí el
núcleo `memoria`, `comun.py` y `config.json`; al terminar se borran las copias.
La primera vez Flet descarga Flutter, Android SDK y Java (varios GB): tarda bastante.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def main():
    demo = "--demo" in sys.argv
    argumentos = [a for a in sys.argv[1:] if a != "--demo"]
    if not argumentos or argumentos[0] not in ("paciente", "cuidador"):
        sys.exit("Uso: python movil/construir.py paciente|cuidador [apk|aab|ipa] [--demo]")
    app, plataforma = argumentos[0], (argumentos[1] if len(argumentos) > 1 else "apk")
    carpeta = RAIZ / "movil" / app
    copia_memoria = carpeta / "memoria"
    copia_comun = carpeta / "comun.py"

    shutil.rmtree(copia_memoria, ignore_errors=True)
    shutil.copytree(RAIZ / "memoria", copia_memoria, ignore=shutil.ignore_patterns("__pycache__"))
    config = json.loads((RAIZ / "config.json").read_text(encoding="utf-8")) if (RAIZ / "config.json").exists() else {}
    if demo:
        config.pop("servidor", None)  # sin dirección de servidor, la app arranca en modo demostración
    (copia_memoria / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy(RAIZ / "movil" / "comun.py", copia_comun)
    # El comando flet está junto al Python que corre este script (por ejemplo en .venv\Scripts).
    flet = Path(sys.executable).with_name("flet.exe" if sys.platform == "win32" else "flet")
    try:
        # --yes acepta instalar lo que falte (Flutter, Java, Android SDK) sin preguntar.
        subprocess.run([str(flet) if flet.exists() else "flet", "build", plataforma, str(carpeta), "--yes"], check=True)
        print(f"\nListo: busca el archivo en {carpeta / 'build'}")
    finally:
        shutil.rmtree(copia_memoria, ignore_errors=True)
        copia_comun.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
