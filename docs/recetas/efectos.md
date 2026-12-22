# Efectos con código

Dos efectos que no necesitan programa de edición: lluvia sobre una filmación de sol, con Python, y diez mil puntos que forman palabras, con Three.js.

Los dos siguen la misma regla: **cada elemento es una función del tiempo**. Dado un segundo, se sabe dónde está cada gota o cada punto, sin mirar el cuadro anterior. Por eso los cuadros se pueden calcular en paralelo y el resultado es siempre el mismo.

## Lluvia en un día de sol

<div class="galeria" markdown>
<figure markdown>
<video controls preload="none" poster="../../media/cuadros/mira-lluvia.jpg" src="../../media/video/mira-lluvia.mp4"></video>
</figure>
</div>

```bash
pip install numpy pillow scipy
python scripts/efectos/lluvia.py plaza.mp4 tormenta.mp4 --dura 8 --inicio 2 --centro 0.42
```

`--inicio` es el segundo en que empieza a llover y `--centro` elige qué parte del plano horizontal queda en el recorte vertical (0 izquierda, 1 derecha). Script: [`scripts/efectos/lluvia.py`](https://github.com/gastongv/codigo-y-agentes/blob/main/scripts/efectos/lluvia.py).

**Tres capas de gotas.** La profundidad sale de mezclar tamaños y velocidades:

| Capa | Gotas | Velocidad | Largo | Desenfoque |
| --- | --- | --- | --- | --- |
| Lejos | 2.600 | 1.900 px/s | 40 px | no |
| Medio | 900 | 2.700 px/s | 85 px | leve |
| Cerca | 110 | 3.900 px/s | 210 px | sí |

**Cada gota es una línea** que cae y vuelve a entrar por arriba:

```python
y = (y0 + v * t) % (H + 400) - 200
x = (x0 - v * viento_acumulado) % (W + 900) - 300
d.line([(x, y), (x + largo * inclinacion, y - largo)], fill=opacidad, width=ancho)
```

**La luz convence más que las gotas.** Sin esto, parece un filtro encima: menos color (62 %), más oscuro (40 %), un poco más frío y bruma arriba.

**El sonido también es código.** Ruido filtrado para el fondo, miles de golpecitos cortos para las gotas y, para el trueno, un chasquido más varios retumbos graves con retardo.

| Qué no convenció | Qué cambió |
| --- | --- |
| La lluvia sonaba a ruido parejo | Gotas sueltas en tres tamaños y ráfagas |
| Las gotas sonaban a burbujas | Ruido corto en lugar de tonos: una gota no tiene nota |
| El trueno tapaba la voz | La tormenta baja sola cuando alguien habla |

## Diez mil puntos que escriben

<div class="galeria" markdown>
<figure markdown>
<video controls preload="none" poster="../../media/cuadros/mira-particulas.jpg" src="../../media/video/mira-particulas.mp4"></video>
</figure>
</div>

Descargá [`scripts/efectos/particulas/index.html`](https://github.com/gastongv/codigo-y-agentes/blob/main/scripts/efectos/particulas/index.html) y abrilo en el navegador. Para probar con tu nombre, agregá las palabras a la dirección:

```text
index.html?palabras=HOLA,ANA,CÓDIGO,*
```

Van hasta cuatro; `*` es el símbolo del canal.

1. **La palabra se escribe en un lienzo invisible** y se anotan los píxeles pintados.
2. **Cada punto se queda con uno de esos píxeles**, elegido al azar con semilla fija.
3. **La tarjeta gráfica hace el viaje.** Cada punto guarda su lugar en todas las palabras, y el sombreador mezcla uno con otro:

```glsl
float k = paso(llega[i]);          // 0 = todavía no sale, 1 = llegó
q = mix(q, lugar_nuevo, k) + desvio * sin(k * 3.14159);
```

El `desvio` hace que se abran en el camino. Sin él, las letras se derriten en vez de explotar.

Para pasarlo a video, [`render.py`](https://github.com/gastongv/codigo-y-agentes/blob/main/scripts/efectos/particulas/render.py) captura cuadro por cuadro:

```bash
python scripts/efectos/particulas/render.py puntos.mp4 9 "palabras=HOLA,ANA,CÓDIGO,*&llega=1,3,5,7"
```

`llega` son los segundos en que se forma cada palabra: si coinciden con los golpes de la música, el efecto gana mucho. Los golpes se sacan como en [Spot tipográfico](tipografico.md).
