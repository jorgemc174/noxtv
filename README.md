# NoxTv

[OwnTV](https://github.com/ahXN00/OwnTV) (GPL-3.0, de ahXN00) con otro icono, nombre y colores. Uso familiar; sin relación con el proyecto original.

No es una copia del código: aquí solo está la capa de marca. Cada día, `compilar.yml` mira si OwnTV tiene versión nueva, la descarga, le aplica la capa y publica el resultado en «Releases», de donde se actualiza la app.

- `marca/res`: recursos con el mismo nombre que los de OwnTV (los sustituyen).
- `marca/codigo/NoxInicio.kt`: ajustes de fábrica (acento naranja).
- `herramientas/aplicar.py`: copia los recursos, cambia «OwnTV» por «NoxTv» en los textos y tres líneas de código (identificador, de dónde se actualiza y la llamada a los ajustes de fábrica). Si OwnTV cambia algo de eso, falla y no publica; la app sigue como estaba.
- `herramientas/generar_marca.py`: rehace `marca/res` si cambia el logo.

Para sacar un cambio de marca sin versión nueva de OwnTV: Actions → NoxTv → Run workflow, con revisión 1 a 4.
