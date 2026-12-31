# 🎆 Feliz 2027, en datos — ¡pon tu nombre y pruébalo!

## 👉 Pruébalo ahora, gratis y sin registro: https://socabdul.github.io/new-year-2027-particles/

1. **Escribe tu nombre**, tu ciudad o tu empresa.
2. Pulsa **«Crear el mío»** y mira: 2.600 partículas forman **2026**, explotan como fuegos
   artificiales sobre Barcelona y se reagrupan en **2027 con tu nombre**.
3. **Descarga tu imagen** y compártela donde quieras. Tarda 10 segundos.

Funciona en el móvil y en el ordenador, sin instalar nada y sin registrarte.
Pruébalo con tu nombre, con el de tu pareja, tu equipo o tu negocio… ¡y compártelo para que lo pruebe todo el mundo! 🎇

---

2.600 partículas de datos forman **2026**, explotan como fuegos artificiales sobre Barcelona
con **gravedad y resistencia del aire reales**, y se reagrupan para formar **2027**.

![2027 formado por partículas doradas](assets/poster-personal.png)

## Vídeo (demostración completa)

- Personal (LinkedIn / X, 1080×1350): `assets/new-year-2027-personal.mp4`
- Kinetic Mobiles (Instagram / Facebook, 1080×1920): `assets/new-year-2027-kinetic.mp4`

## Cómo funciona

- Cada partícula es un punto de datos muestreado de la máscara del texto «2026» / «2027».
- Los fuegos artificiales se integran analíticamente con arrastre: `x = x0 + v/k·(1−e^(−kt))`,
  con término de gravedad en el eje Y. Nada de zoom sobre una foto: movimiento real, fotograma a fotograma.
- Render con Python (NumPy + Pillow) y FFmpeg a 30 fps.

```bash
pip install numpy pillow
python3 render.py personal   # o: python3 render.py kinetic
```

## Versión interactiva

Abre `index.html`, escribe tu nombre o tu ciudad y las partículas lo forman en directo.
Puedes descargar tu imagen. Todo corre en tu navegador, sin servidor.

---

Hecho por **Abdullah Fasih**, estudiante de Ciencia de Datos en Barcelona.
Si quieres el tuyo con tu nombre, coméntalo en la publicación. 🎇
