# SNEK • The Arcade Classic

Open index.html in a modern browser. All assets are included. For GitHub Pages, place index.html at your publishing root.

Swipe, tap an arrow or press WASD or the arrow keys to start. Space pauses and resumes. Turn perpendicular to the snake to change direction. Each apple earns a point. Pick a speed in Settings. Scores, skins and settings use local browser storage when available. Moving the file or clearing browser data can reset progress.

Classic has solid walls. Endless wraps around. Survival adds blocks. Time Attack wraps around and gives you 60 seconds. Maze changes every five apples. Avoid your tail in every mode.

## Development
Edit game.py and run `python build.py` with Python 3. The build embeds the game, loop.mp3 and Brython 3.13.2 in index.html. The bundled runtime uses the page URL for inline loading and an English locale. See BRYTHON-LICENSE.txt for the runtime license. The instrumental was generated with OpenAI Sound.
