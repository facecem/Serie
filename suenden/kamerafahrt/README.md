# Kamerafahrt

Bilder als bild1.png (Wrath) und bild2.png (Envy) mit durchsichtigem Hintergrund hier ablegen, sonst gelten die Platzhalter.

    npm i three@0.160 && cp node_modules/three/build/three.module.js .
    node film.js
    ffmpeg -framerate 120 -i f/%04d.jpg -vf "tmix=frames=4,framestep=4,setpts=N/30/TB,noise=alls=5:allf=t" -r 30 -crf 16 -pix_fmt yuv420p out.mp4
