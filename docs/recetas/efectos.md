# Efectos con código

Dos efectos que no necesitan programa de edición: lluvia en un callejón seco, con Python, y diez mil puntos que forman palabras, con Three.js.

Los dos siguen la misma regla: **cada elemento es una función del tiempo**. Dado un segundo, se sabe dónde está cada gota o cada punto, sin mirar el cuadro anterior. Por eso los cuadros se pueden calcular en paralelo y el resultado es siempre el mismo.

## Lluvia donde no llovía

<div class="galeria" markdown>
<figure markdown>
<video controls preload="none" poster="../../media/cuadros/mira-lluvia.jpg" src="../../media/video/mira-lluvia.mp4"></video>
</figure>
</div>

La imagen es un cuadro de [este clip libre de Mixkit](https://mixkit.co/free-stock-video/narrow-and-old-alley-in-venice-4600/) (bajar en 1080p):

```bash
pip install numpy opencv-python scipy onnxruntime
ffmpeg -i callejon.mp4 -vf "select=eq(n\,10)" -frames:v 1 calle.png
python scripts/efectos/lluvia.py calle.png lluvia.mp4 --dura 8 --inicio 2
```

`--inicio` es el segundo en que empieza a llover. Con `--cuadros 90 150` saca solo esos cuadros, para probar rápido. La primera vez baja el modelo de profundidad (99 MB). Script: [`scripts/efectos/lluvia.py`](https://github.com/gastongv/codigo-y-agentes/blob/main/scripts/efectos/lluvia.py).

**Primero, la distancia.** [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2), una IA gratuita, estima qué tan lejos está cada píxel. De ahí sale todo lo demás:

| Qué | Cómo usa la distancia |
| --- | --- |
| Gotas | Cada una tiene la suya: cerca es grande y borrosa, lejos es finita. Si hay una pared más cerca, no se dibuja |
| Bruma | Tapa más cuanto más lejos |
| Piso | Es el plano donde la distancia crece pareja hacia el horizonte. Solo ahí hay charcos y salpicaduras |
| Reflejo | Cada punto de la pared se espeja respecto de donde esa pared toca el piso |

```python
if G["Z"][y, x] < z_gota: continue          # algo la tapa
reflejo_y = 2 * y_donde_toca_el_piso - y    # el espejo
```

**La luz convence más que las gotas.** Menos color, más oscuro, un poco más frío, y un farol que se enciende y tiembla en el charco.

**El sonido también es código.** Ruido filtrado para el fondo, miles de golpecitos cortos para las gotas y, para el trueno, un chasquido más varios retumbos graves con retardo.

| Qué no convenció | Qué cambió |
| --- | --- |
| Rayas blancas iguales en todo el cuadro: se notaba pegado | Gotas con distancia, que pasan por detrás de las cosas |
| Llovía sobre una persona y seguía seca | Una toma sin personas |
| Con sol fuerte quedaban manchas de luz en las paredes | Una toma con luz pareja: el sol no se puede borrar |
| El piso seguía seco | Piso oscuro, con reflejo y aros |
| Las gotas sonaban a burbujas | Ruido corto en lugar de tonos: una gota no tiene nota |

**Para otra imagen** hay que ajustar cuatro valores al principio del script: la focal, la altura de la cámara, el punto de fuga y el lugar del farol.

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
