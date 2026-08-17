# secretscan

Script en Python que revisa tus cambios antes de hacer commit y bloquea el
commit si detecta algo que parece un secreto (API keys, tokens, private keys,
contraseñas, connection strings, etc).

## Por qué es distinto a leer todo el repo

- Solo escanea el **diff** (lo que estás a punto de commitear), nunca el
  archivo completo. Así no importa si tu proyecto tiene un millón de
  caracteres — solo miramos lo que cambió.
- Guarda una **memoria** en `.secretscan/memory.json` con los hallazgos que
  ya marcaste como falsos positivos, para no volver a alertarte sobre lo
  mismo cada vez.

## Instalación

Desde la carpeta de este proyecto:

```bash
./install.sh /ruta/a/tu/repo
```

Esto instala un git hook de `pre-commit` en ese repo. A partir de ahí, cada
`git commit` corre el scanner automáticamente.

## Uso

**Automático:** simplemente hacé `git add` + `git commit` como siempre. Si
hay un hallazgo, el commit se bloquea y te muestra el archivo, la línea y el
tipo de secreto detectado.

**Manual (sin hacer commit):**
```bash
python3 -m secretscan.cli list
```

**Aceptar un falso positivo** (el comando exacto te lo muestra el propio
scanner cuando encuentra algo):
```bash
python3 -m secretscan.cli accept <fingerprint> "<archivo>" "<patrón>"
```

**Auditar un commit puntual ya hecho** (no todo el historial, para no gastar
tiempo/tokens de más):
```bash
python3 -m secretscan.cli scan-commit HEAD~2
```

**Escanear un proyecto existente desde cero** (útil al conectar el scanner a
un repo X que ya tiene código/historia):
```bash
# Modo reporte: solo muestra qué encontró, no bloquea nada
python3 -m secretscan.cli --repo /ruta/al/repo-x scan-all

# Modo baseline: acepta todo lo encontrado como "conocido", para que el
# hook de ahí en adelante solo avise de secretos NUEVOS (no de los legacy)
python3 -m secretscan.cli --repo /ruta/al/repo-x scan-all --init-baseline
```
⚠️ Marcar algo como "conocido" no lo hace seguro — solo evita que bloquee
futuros commits. Si el escaneo inicial encuentra un secreto real y vigente,
rotalo igual.

## Patrones detectados (Fase 1 — solo regex, sin entropía)

- AWS Access Key / Secret Key
- GitHub tokens (PAT, OAuth, App, fine-grained)
- Google API Key
- Slack tokens y webhooks
- Stripe live keys
- Private key headers (RSA/EC/OPENSSH/PGP)
- JWT
- Asignaciones genéricas de `api_key`, `secret`, `password`
- Connection strings de bases de datos con usuario:contraseña embebidos

Ver/editar patrones en `secretscan/patterns.py`.

## Correr los tests

```bash
pip install pytest --break-system-packages
python3 -m pytest tests/ -v
```

## Próximos pasos (Fase 2 en adelante)

- Detección por entropía para secretos que no matchean un patrón conocido
- Archivo de configuración `.secretscanrc` para excluir paths o agregar
  patrones custom
- Modo CI (para correr en GitHub Actions, no solo local)
