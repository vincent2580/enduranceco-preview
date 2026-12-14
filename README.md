# enduranceco-preview

Vista previa de la web de Endurance & Co: **https://preview.enduranceco.es**

Aquí no se edita nada a mano. Este repositorio solo publica, con GitHub Pages, lo que haya en la rama **`preview`** de
[`vincent2580/enduranceco-web`](https://github.com/vincent2580/enduranceco-web), marcado como vista previa:

- cada página lleva `noindex,nofollow` y una etiqueta fija «VISTA PREVIA · no es la web publicada · <commit>»;
- `robots.txt` bloquea todo y no hay `CNAME` (el dominio `preview.enduranceco.es` está en Settings → Pages);
- `preview-sha.txt` dice qué commit de `enduranceco-web` se está viendo.

## Vista previa de Alejandro
Si existe la rama **`preview-alejandro`** en `enduranceco-web`, se publica también en
**https://preview.enduranceco.es/alejandro/**, con los enlaces adaptados a esa carpeta y la etiqueta
«VISTA PREVIA de Alejandro». Así Alejandro (y su Claude) prueba cambios sin mezclarlos con la vista previa común.
Se actualiza con el mismo workflow (cada 10 min o con «Run workflow»).

## Cuándo se actualiza
- **Sola, cada 10 minutos** (`.github/workflows/preview.yml`). GitHub a veces arranca estas ejecuciones con retraso
  (10–30 min). Si el commit ya está publicado, la ejecución termina sin hacer nada.
- **Al momento:** pestaña **Actions → preview → Run workflow** (o `gh workflow run preview.yml -R vincent2580/enduranceco-preview`).
  La casilla «force» vuelve a publicar aunque el commit ya esté.
- No hay aviso automático desde `enduranceco-web`: eso exigiría guardar un token personal como secreto en aquel
  repositorio. El reloj de 10 minutos, el botón y Smith bastan.
- GitHub pausa los workflows programados de un repositorio público tras 60 días sin commits: si pasa, Actions → preview →
  «Enable workflow».

## Cómo se usa (resumen)
1. El cambio se hace en una rama de `enduranceco-web` (`claude/…`, `smith/…`) y se lleva a `preview`.
2. Se mira en https://preview.enduranceco.es (móvil y ordenador).
3. Para publicarlo: pull request a `main` en `enduranceco-web`, que fusiona una persona. `main` = la web real (~1 min).

Las reglas completas están en `CLAUDE.md` y `.claude/skills/enduranceco-web/SKILL.md` de `enduranceco-web`.

## Archivos
- `.github/workflows/preview.yml` – comprueba el commit de `preview`, lo descarga (repositorio público, sin token), lo marca y lo publica.
- `tools/make_preview.py` – añade `noindex` y la etiqueta, quita `CNAME`, escribe `robots.txt` y `preview-sha.txt`; con `--prefix /alejandro` adapta los enlaces a esa carpeta.
