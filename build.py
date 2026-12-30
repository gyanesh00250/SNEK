from pathlib import Path
import base64
shell="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1,user-scalable=no"><title>SNEK • The Arcade Classic</title>
<style>body{margin:0;background:#101310;display:grid;place-items:center;height:100vh;height:100dvh;overflow:hidden;touch-action:none}canvas{width:min(100vw,55.5555vh);width:min(100vw,55.5555dvh);touch-action:none;cursor:pointer;user-select:none}</style>
<script>RUNTIME</script><body onload="brython()"><audio id=music loop src="data:audio/mpeg;base64,TRACK"></audio><canvas width=800 height=1440 id=game aria-label="SNEK arcade game"></canvas><script type=text/python>
SOURCE
</script></body></html>"""
Path('index.html').write_text(shell.replace('SOURCE',Path('game.py').read_text()).replace('TRACK',base64.b64encode(Path('loop.mp3').read_bytes()).decode()).replace('RUNTIME','/*'+Path('BRYTHON-LICENSE.txt').read_text()+'*/'+Path('brython.js').read_text()))
