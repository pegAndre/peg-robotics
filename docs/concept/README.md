# Concept visivi

> **Direzione attuale (15 dic 2026): scimmietta bipede v3 con faccia A "visiera"** (render 17-19): alta circa 42 cm, busto snello e robusto con telaio in alluminio, braccia e gambe robuste con pinze a tre dita, coda segmentata con LED, un unico display curvo dietro vetro scuro per gli occhi. Le immagini precedenti restano come storico delle alternative.

Prime immagini di concept del robot (15 dicembre 2026), generate con IA (ElevenLabs, modello gpt-image-2.5-sunburst). Servono solo come ispirazione: design originale, non sono disegni tecnici.

| File | Cosa mostra |
|---|---|
| `01-render-prodotto.png` | Render prodotto: testa tonda con due display-occhi e camera, collo snodato, alette, corpo a ruote bianco/giallo stampato in 3D, vano sul dorso |
| `02-in-cucina.png` | Il robot in una cucina di casa, al mattino, mentre guarda la persona (scenario "Buongiorno") |
| `04-scimmietta-schizzo.png` (+ `.svg`) | **Scimmietta**: schizzo vettoriale, vista frontale e laterale. Muso crema a cuore, occhi su display, camera sopra gli occhi, orecchie con microfoni, collo a 3 assi, braccine, pulsante STOP, vano sul dorso, coda con LED di stato, corpo a ruote |
| `05-scimmietta-studio.png` | **Scimmietta 3D**: render in studio mentre tiene una scatola con le due pinze |
| `06-scimmietta-testa.png` | **Scimmietta 3D**: dettaglio testa (occhi su display, camera, orecchie con microfoni, antenna LED) |
| `07-scimmietta-salotto-scatola.png` | **Scimmietta 3D**: in salotto mentre porta una scatola |
| `08-scimmietta-raccoglie.png` | **Scimmietta 3D**: si piega e raccoglie una pallina da terra con un braccio |
| `09-bipede-studio.png` | **Scimmietta bipede**: in studio mentre cammina, braccia che oscillano |
| `10-bipede-testa.png` | **Scimmietta bipede**: dettaglio testa e collo |
| `11-bipede-cammina-scatola.png` | **Scimmietta bipede**: cammina in salotto portando una scatola |
| `12-bipede-raccoglie.png` | **Scimmietta bipede**: accovacciata mentre raccoglie una pallina da terra |
| `13-tre-facce-affiancate.png` | **v3**: busto più sottile e robusto (telaio in alluminio), braccia e gambe più grandi, con le 3 facce a confronto |
| `14-faccia-A.png` | **Faccia A, visiera**: un unico display curvo dietro vetro scuro, camera al centro, muso crema con griglia altoparlante |
| `15-faccia-B.png` | **Faccia B, scimpanzé**: arcata sopraccigliare, occhi a display incassati, muso grande con narici e bocca |
| `16-faccia-C.png` | **Faccia C, occhi-telecamera**: due telecamere stereo come occhi, con anello LED animato come iride |
| `17-visiera-cammina.png` | **v3 faccia A (scelta)**: in studio mentre cammina |
| `18-visiera-scatola.png` | **v3 faccia A (scelta)**: cammina in salotto portando una scatola |
| `19-visiera-raccoglie.png` | **v3 faccia A (scelta)**: accovacciata mentre raccoglie una pallina |
| `20-foto-ia-visiera-cammina.png` | **Foto IA** (ElevenLabs, gpt-image-2.5-sunburst) della v3 con visiera mentre cammina, come confronto realistico con i render 3D |
| `03-dettaglio-testa.png` | Dettaglio della testa: occhi su display rotondi, camera, microfoni, becco, antennine, giunto del collo |

I render 05-08 sono fatti in Blender (Cycles) con il modello 3D procedurale `3d/scimmietta_blender.py` (altezza circa 66 cm, due braccia con pinze a tre dita, base a 3 ruote omnidirezionali). I render 13-16 usano `3d/scimmietta_v3_blender.py` (scene `lineup`, `face`, `full`, `room`, `pick`, con `--face A|B|C`). I render 09-12 usano `3d/scimmietta_bipede_blender.py` (scene `studio`, `head`, `room`, `pick`). Per rifarli: `pip install bpy` (Python 3.11), poi `python scimmietta_blender.py --scene studio|head|room|reach --out file.png` (l'immagine degli occhi `eye.png` va in `/tmp/render/`).

Da fare: foto IA della scimmietta (render prodotto, in casa, dettaglio testa), poi base di ricarica e variante bipede. Bloccate oggi dal limite giornaliero del piano gratuito.
