"""Verifica una copia local de una release sin instalar ni ejecutar sus archivos."""
import argparse
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import BadZipFile, ZipFile

BASE = "https://github.com/AleCaceres1/clinica-santafe-releases/releases"
MANIFEST = "ClinicaSantaFe.appinstaller"
IDENTITY = ("Name", "Publisher", "Version", "ProcessorArchitecture")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def verify(tag, directory):
    require(re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag), "Etiqueta inválida")
    sums = Path(__file__).resolve().parent / "checksums" / (tag + ".sha256")
    names = set()
    for line in sums.read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) and name not in names,
                "Nombre inválido o duplicado en el registro")
        require(digest(directory / name) == expected, f"SHA-256 distinto en {name}")
        names.add(name)

    require(MANIFEST in names, "Falta el manifiesto en el registro")
    root = ET.parse(directory / MANIFEST).getroot()
    require(root.get("Uri") == f"{BASE}/latest/download/{MANIFEST}", "Canal inesperado")
    main = root.find("{*}MainPackage")
    require(main is not None and main.get("Version") == tag[1:] + ".0",
            "La versión de la aplicación no coincide con la etiqueta")
    require(main.get("Publisher") == "CN=ManumarDev", "Editor inesperado")
    packages = [main] + root.findall("{*}Dependencies/{*}Package")
    require(len(packages) == 2, "Se esperaba la aplicación y su runtime")
    remaining = {name for name in names if name.endswith(".msix")}
    for package in packages:
        uri = package.get("Uri", "")
        name = uri.rsplit("/", 1)[-1]
        require(name in remaining and uri == f"{BASE}/download/{tag}/{name}",
                f"Referencia inesperada en {name}")
        remaining.remove(name)
        with ZipFile(directory / name) as archive:
            require("AppxSignature.p7x" in archive.namelist(), f"Falta la firma en {name}")
            identity = ET.fromstring(archive.read("AppxManifest.xml")).find("{*}Identity")
            for field in IDENTITY:
                require(identity is not None and package.get(field)
                        and package.get(field) == identity.get(field),
                        f"{field} no coincide en {name}")
    require(not remaining, "Hay paquetes del registro sin referencia")
    print(f"{tag} OK · {len(names)} archivos · SHA-256 e identidades coinciden")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", help="Ejemplo: v3.0.0")
    parser.add_argument("directory", type=Path, help="Carpeta de archivos descargados")
    args = parser.parse_args()
    try:
        verify(args.tag, args.directory)
    except (ValueError, OSError, ET.ParseError, BadZipFile, KeyError) as error:
        sys.exit(f"Verificación fallida: {error}")
