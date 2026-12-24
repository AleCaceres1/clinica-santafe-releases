# Clínica Santa Fe · Distribución para Windows x64

Este repositorio distribuye instaladores de Clínica Santa Fe. El código fuente de la aplicación y el backend se mantienen por separado.

- [Versiones publicadas](https://github.com/AleCaceres1/clinica-santafe-releases/releases)
- [Manifiesto de actualización estable](https://github.com/AleCaceres1/clinica-santafe-releases/releases/latest/download/ClinicaSantaFe.appinstaller)

El enlace estable cambia con cada publicación. Para comprobar una versión concreta, descargá los archivos adjuntos de su etiqueta y conservá sus nombres originales. Los archivos de código fuente generados por GitHub quedan fuera de esta verificación.

## Comprobar una descarga

Usá una copia de este repositorio obtenida de un commit de confianza. Con Python 3.9 o posterior, ejecutá desde la raíz del repositorio en Windows el siguiente ejemplo para v3.0.0.

```powershell
py -3 verify_release.py v3.0.0 "C:\Descargas\Clinica\v3.0.0"
```

El verificador funciona sin conexión y no instala software. Comprueba los SHA-256 registrados en [checksums](checksums/), las URL de actualización y la identidad de los paquetes MSIX. La carpeta debe contener todos los archivos enumerados para la versión elegida. El verificador ignora archivos adicionales.

El verificador comprueba la presencia de la firma. Para validar la firma y su cadena de confianza, usá SignTool del SDK de Windows desde una consola de desarrollador en la carpeta de descarga.

```powershell
signtool verify /pa /v Clinica.Frontend_3.0.0.0_x64.msix
signtool verify /pa /v Microsoft.WindowsAppRuntime.2.msix
```

Si falla una comprobación, detené la instalación y consultá al administrador. Confirmá la identidad del editor por un canal independiente antes de confiar en un certificado.

## Mantenimiento

1. Revisá la firma y la identidad de cada paquete antes de distribuirlo. No incluyás claves privadas, credenciales ni datos de pacientes.
2. Comprobá que el manifiesto apunte a los archivos de la etiqueta y conserve el canal estable. Probá la actualización en un equipo de prueba.
3. Generá el registro de hashes a partir de los originales aprobados antes de publicar. Usá una línea por archivo con el SHA-256 en minúsculas, dos espacios y el nombre. Verificá la carpeta y revisá el registro en un PR.
4. Tras publicar, descargá los adjuntos y repetí la verificación. Si un archivo cambia, investigá la diferencia y publicá una versión nueva en lugar de sobrescribir la anterior.

Los registros de v1.0.0 a v3.0.0 se calcularon a partir de los adjuntos ya publicados y se cotejaron con los hashes de GitHub. Permiten detectar cambios posteriores. No acreditan por sí solos el origen de los binarios ni bloquean automáticamente las actualizaciones.
