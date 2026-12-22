# Revisar un video con IA

Una IA que mira y escucha video sirve de segunda opinión: encuentra palabras cortadas, música que tapa la voz o textos que duran poco. También inventa, y con el mismo tono seguro con el que acierta.

## Qué pasó

En la revisión de un spot, la IA citó un cartel en el segundo 6,67: «Y vos dormís.». Ese cartel no existía; en ese cuadro decía «¿Quién responde?». Además aseguró que no había ninguna marca a la vista, y en un celular se veía un logo.

En la misma respuesta acertó con otros defectos reales: un dibujo que tapaba un texto y un destello gris. Por eso conviene usarla, y por eso hay que comprobarla.

## Cómo comprobar

1. **Pedí el segundo exacto** de cada defecto. Sin segundo, no se puede verificar.
2. **Sacá ese cuadro** y miralo:

    ```bash
    ffmpeg -ss 6.67 -i video.mp4 -frames:v 1 cuadro.png
    ```

3. **Medí lo que se pueda medir.** El volumen, con `ebur128`; los cortes contra la música, comparando cuadros; los subtítulos, contra los tiempos de la voz.
4. **Recién ahí corregí.**

## Cómo preguntar

- Preguntas cerradas y pocas: «¿se entiende la voz en el segundo 10?» rinde más que «¿qué te parece?».
- Pedile que separe **lo que vio** de **lo que supone**.
- Pedile que cite los textos tal cual. Si cita uno que no pusiste, desconfiá del resto.
- Para el audio, mandale solo el audio: responde más rápido y no se distrae con la imagen.

## Qué le sale bien y qué no

| Le sale bien | Hay que comprobarlo |
| --- | --- |
| Palabras mal pronunciadas o cortadas | Textos en pantalla |
| Voz tapada por música o efectos | Logos y marcas |
| Ruidos, clics, finales bruscos | Segundos exactos |

La IA ayuda. El que firma sos vos.
