# Cortos

Cada corto explica en 15 a 25 segundos cómo se arma una cosa: qué se hace, con qué herramienta, por qué esa y dónde sirve. Acá está cada uno con su explicación completa.

Los cortos salen en TikTok, en [@codigoyagentes](https://www.tiktok.com/@codigoyagentes).

El más nuevo está primero.

## 11 · La IA revisó mi video y mintió

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-11.jpg" src="../media/video/corto-11.mp4"></video>
</figure>

</div>

**Qué se hace.** Comprobar lo que dice una IA cuando revisa un video.

**Con qué.** [ffmpeg](https://ffmpeg.org/), para sacar el cuadro exacto.

**Por qué.** La IA citó un cartel que no existía. Con el segundo y el cuadro, se ve en un momento si dice la verdad.

**Dónde sirve.** En cualquier trabajo donde una IA revisa por vos.

**El paso a paso:** [Revisar un video con IA](../recetas/revisar-con-ia.md).

## 10 · 10.000 puntos que escriben

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-10.jpg" src="../media/video/corto-10.mp4"></video>
</figure>

</div>

**Qué se hace.** Diez mil puntos que forman palabras, explotan y arman otra.

**Con qué.** [Three.js](https://threejs.org/), gratuito.

**Por qué.** La palabra se escribe en un lienzo invisible y cada punto se queda con un píxel. Cambiar la palabra es cambiar un texto.

**Dónde sirve.** En intros, cierres y títulos.

**El paso a paso:** [Efectos con código](../recetas/efectos.md). Probalo con tu nombre: [`scripts/efectos/particulas`](https://github.com/gastongv/codigo-y-agentes/tree/main/scripts/efectos/particulas).

## 09 · Hice llover donde no llovía

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-09.jpg" src="../media/video/corto-09.mp4"></video>
</figure>

</div>

**Qué se hace.** Una tormenta en un callejón seco: lluvia, charcos con reflejo, relámpago y trueno.

**Con qué.** Python, con NumPy y OpenCV, y [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2), una IA gratuita que mide distancias. El sonido también es sintético.

**Por qué.** Con la distancia de cada cosa, las paredes tapan las gotas y el piso refleja. Sin eso, la lluvia parece pegada.

**Dónde sirve.** En intros, historias y para cambiar el clima de un plano.

**El paso a paso:** [Efectos con código](../recetas/efectos.md). El script está en [`scripts/efectos/lluvia.py`](https://github.com/gastongv/codigo-y-agentes/blob/main/scripts/efectos/lluvia.py).

## 08 · Un comercial 3D con código

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-08.jpg" src="../media/video/corto-08.mp4"></video>
</figure>

</div>

**Qué se hace.** Un comercial 3D sin cámara: la escena es código.

**Con qué.** [Three.js](https://threejs.org/), una librería gratuita de gráficos 3D.

**Por qué.** Se calcula al doble de tamaño y después se achica, así el texto queda nítido.

**Dónde sirve.** En lanzamientos y presentaciones de producto.

**El paso a paso:** [Comercial 3D](../recetas/tres-d.md).

## 07 · La música baja sola

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-07.jpg" src="../media/video/corto-07.mp4"></video>
</figure>

</div>

**Qué se hace.** Que la música baje sola cuando alguien habla.

**Con qué.** Un compresor con cadena lateral, que viene en [ffmpeg](https://ffmpeg.org/).

**Por qué.** Escucha la voz y baja la música unos seis decibeles; cuando la voz calla, vuelve a subir.

**Dónde sirve.** En tutoriales, podcasts y anuncios.

**El paso a paso:** [Música, efectos y mezcla](../recetas/audio.md).

## 06 · Caricaturas por partes

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-06.jpg" src="../media/video/corto-06.mp4"></video>
</figure>

</div>

**Qué se hace.** Una caricatura que se mueve por partes: ojos, boca y brazos.

**Con qué.** [DiceBear](https://www.dicebear.com/), una biblioteca gratuita de personajes.

**Por qué.** Cada parte es una pieza suelta, así que la expresión cambia en la palabra justa.

**Dónde sirve.** En historias, explicadores y anuncios.

**El paso a paso:** [Animación 2D con HTML](../recetas/animacion-2d.md).

## 05 · Que tu video no suene bajo

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-05.jpg" src="../media/video/corto-05.mp4"></video>
</figure>

</div>

**Qué se hace.** Llevar el volumen de un video al nivel de las redes.

**Con qué.** [ffmpeg](https://ffmpeg.org/), que mide el volumen y lo corrige.

**Por qué.** A -14 LUFS el video suena parejo con el resto. La ganancia sube todo y el limitador frena los picos.

**Dónde sirve.** En reels, podcasts y anuncios.

**El paso a paso:** [Música, efectos y mezcla](../recetas/audio.md).

## 04 · Tu aplicación en un video

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-04.jpg" src="../media/video/corto-04.mp4"></video>
</figure>

</div>

**Qué se hace.** Mostrar la aplicación real en un video, no un dibujo.

**Con qué.** [Playwright](https://playwright.dev/), una herramienta gratuita que maneja el navegador.

**Por qué.** Saca capturas a cuatro veces el tamaño, así la cámara se acerca y no se pixela.

**Dónde sirve.** En demos, tutoriales y lanzamientos.

**El paso a paso:** [Producto en pantalla](../recetas/producto-en-pantalla.md).

## 03 · De horizontal a vertical

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-03.jpg" src="../media/video/corto-03.mp4"></video>
</figure>

</div>

**Qué se hace.** Pasar un plano horizontal a vertical sin que pierda nitidez.

**Con qué.** [ffmpeg](https://ffmpeg.org/), gratuito.

**Por qué.** Partiendo de un original en 4K, el recorte vertical mide 1216 × 2160: sobra detalle para 1080 × 1920.

**Dónde sirve.** En reels, historias y anuncios.

**El paso a paso:** [Filmación real de archivo](../recetas/filmacion-real.md).

## 02 · Una palabra por golpe

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-02.jpg" src="../media/video/corto-02.mp4"></video>
</figure>

</div>

**Qué se hace.** Un video sin locutor donde cada palabra cae en un golpe de la música.

**Con qué.** [librosa](https://librosa.org/), una librería gratuita que escucha la canción y devuelve el segundo exacto de cada golpe.

**Por qué.** Con esa lista, un programa ubica una palabra por golpe. Cambiar la canción es volver a correr.

**Dónde sirve.** En anuncios cortos, promos y lanzamientos.

**El paso a paso:** [Spot tipográfico](../recetas/tipografico.md).

## 01 · Subtítulos que se sincronizan solos

<div class="galeria" markdown>

<figure markdown>
<video controls preload="none" poster="../media/cuadros/corto-01.jpg" src="../media/video/corto-01.mp4"></video>
</figure>

</div>

**Qué se hace.** Subtítulos que marcan cada palabra en el momento en que se dice, sin escribir un solo tiempo a mano.

**Con qué.** [edge-tts](https://github.com/rany2/edge-tts), una herramienta gratuita que genera la voz y además devuelve el instante en que empieza y termina cada palabra.

**Por qué.** Con esos tiempos, un programa arma los grupos de palabras y los ubica solo. Si cambia una frase, se regenera la voz y los subtítulos se acomodan.

**Dónde sirve.** En cualquier video narrado: reels, tutoriales, anuncios.

**El paso a paso:** [Voz en off gratis](../recetas/voz.md) y [Subtítulos](../recetas/subtitulos.md). El script completo está en [`scripts/voz/voces.py`](https://github.com/gastongv/codigo-y-agentes/blob/main/scripts/voz/voces.py).

Música de los cortos: "Digital Lemonade" de Kevin MacLeod (incompetech.com), licencia CC BY 4.0. En el 02 suena también "Tech Live", del mismo autor. Filmación del 09: [Mixkit](https://mixkit.co/).
