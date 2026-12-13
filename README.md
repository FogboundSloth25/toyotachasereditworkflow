# Midnight Chaser • JZX100

Вертикальный 3D-эдит под трек из assets/track.m4a. Белая Toyota Chaser Tourer V проезжает сквозь два стилизованных кроссовера. Сцена вымышленная. Свет, кузова, колёса, разлёт обломков и движение камер рассчитываются в 3D. Звук двигателя и ударов синтезирован.

В GitHub Actions выбери Midnight Chaser 3D и запусти Run workflow. В артефакте Chaser100 лежат видео 1080×1920, 30 кадров в секунду, и контрольные кадры. Сборка использует OpenGL через Mesa, Python и FFmpeg.

За геометрию отвечает scripts/mesh.py, за материалы и город отвечает scripts/visuals.py. Монтаж и камеры находятся в scripts/render.py, звуковые эффекты в scripts/sound.py. Основной фотореференс хранится в assets/chaser-reference.png.

## Фотографии для сравнения

На Wikimedia Commons есть парные фотографии Toyota Chaser Tourer V TRD Sports Trim JZX100 [спереди](https://commons.wikimedia.org/wiki/File:Toyota_Chaser_Tourer_V_%28TRD_Sports_Trim%29_%28JZX100%29.jpg) и [сзади](https://commons.wikimedia.org/wiki/File:Toyota_Chaser_Tourer_V_%28TRD_Sports_Trim%29_%28JZX100%29_Rear.jpg). Сами фотографии в кадры не вставлены.
