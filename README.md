# NetScope

NetScope es una herramienta educativa de análisis de redes escrita en Python. Permite resolver un host autorizado, comprobar puertos TCP mediante conexiones estándar, asociar puertos abiertos a servicios conocidos y exportar resultados reproducibles.

Está pensada como proyecto de portfolio: muestra diseño modular, concurrencia, manejo de errores, `argparse`, `logging`, serialización JSON/CSV, pruebas automatizadas y empaquetado moderno de Python.

> Uso ético: ejecutá NetScope únicamente contra sistemas, redes y direcciones para los que contés con autorización explícita. No incluye explotación, autenticación, enumeración agresiva ni acciones destructivas.

## Características

- Escaneo TCP por conexión con `socket`.
- Host, puertos individuales y rangos de puertos configurables.
- Resolución DNS IPv4/IPv6 antes del escaneo.
- Identificación básica mediante una tabla de puertos de servicios conocidos.
- Concurrencia configurable con `ThreadPoolExecutor`.
- Timeout, modo detallado, logs y manejo de fallos de red.
- Exportación de informes a JSON y CSV.
- Tests con `pytest` aislados de Internet y hosts externos.

## Tecnologías

- Python 3.12 o superior
- Biblioteca estándar: `argparse`, `socket`, `concurrent.futures`, `logging`, `json`, `csv`, `pathlib`, `typing`
- `pytest` para tests

## Instalación

En PowerShell, desde la carpeta del proyecto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[test]"
```

Si PowerShell bloquea la activación, podés ejecutar temporalmente `Set-ExecutionPolicy -Scope Process Bypass` o usar `cmd` y `.venv\Scripts\activate.bat`.

## Configuración y uso

El único argumento posicional es el host autorizado. `--ports` acepta puertos separados por comas y rangos inclusivos. El timeout está expresado en segundos.

```powershell
python -m netscope 127.0.0.1 --ports 22,80,443
python -m netscope 127.0.0.1 --ports 1-1000 --timeout 0.5 --workers 80
python -m netscope scanme.example --ports 22,80,443 --json resultado.json
python -m netscope 127.0.0.1 --ports 1-100 --csv resultado.csv --verbose
python -m netscope 127.0.0.1 --ports 80,443 --log-file logs\netscope.log
```

También se instala el comando `netscope` al usar `pip install -e .`:

```powershell
netscope 127.0.0.1 --ports 22,80,443
```

## Ejemplo de salida

```text
NetScope report for: 127.0.0.1
Resolved addresses: 127.0.0.1
Ports scanned: 3 | Open: 1 | Closed: 2 | Filtered: 0 | Errors: 0
Duration: 0.02 seconds

Open ports:
  PORT   SERVICE
  80     http
```

Un informe JSON de ejemplo está disponible en `examples/example_output.json`.

## Estructura

```text
netscope/
├── examples/
│   └── example_output.json
├── src/netscope/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── dns.py
│   ├── exporters.py
│   ├── main.py
│   ├── models.py
│   ├── scanner.py
│   ├── services.py
│   └── utils.py
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_dns.py
│   ├── test_exporters.py
│   ├── test_scanner.py
│   ├── test_services.py
│   └── test_utils.py
├── .gitignore
├── LICENSE
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Testing

Instalá las dependencias de test y ejecutá:

```powershell
pytest
```

Los tests sustituyen las llamadas de red mediante mocks, así que no escanean Internet ni requieren puertos locales abiertos.

## Limitaciones

- Solo analiza TCP usando conexiones completas; no realiza escaneo UDP ni técnicas sigilosas.
- Un firewall puede hacer que un puerto aparezca como filtrado o produzca un error.
- La detección de servicios se basa en números de puerto conocidos; no inspecciona banners ni autentica servicios.
- El resultado representa el estado observado en ese momento y desde esa red.

## Uso ético

Solicitá autorización escrita antes de escanear recursos que no administrás. Respetá las políticas de la organización, la legislación local y los límites acordados. Para prácticas, usá `localhost`, máquinas propias o un laboratorio aislado.

## Roadmap

- Soporte opcional para lectura pasiva de banners en servicios permitidos.
- Perfiles de escaneo conservador para laboratorios.
- Informes HTML.
- Exclusión de puertos y carga de perfiles desde archivos.
- Métricas de duración por puerto.

## Licencia

Este proyecto se distribuye bajo la [licencia MIT](LICENSE).
