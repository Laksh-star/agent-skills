# The look, and how to draw more of it

**World.** Every picture is SVG in a 1200 x 900 space, origin top left. The kit traces your flat shapes with a pen, hatches dark areas, washes colour in and tears the edges. So: draw **flat shapes with clear colour steps**; the pen finds the edges by itself. Do not add black outlines.

**Colour.** Plaster cream `#e9dcbc`, dado green `#739a86`, floor red `#8f4636`, teak `#6b4528`, shutter teal `#58857c`, brass `#d8b04a`, brick `#b5633f`, night `#1b2444` to `#3a4170`, evening `#f7ecd0` to `#fbd2a0`. Skin and ground must differ clearly in lightness, or bare legs vanish into the floor.

**Fine marks** (creases, highlights, glows, stitches): wrap in `cast.Fx(svg)` or use `cast.line(...)`. The broad pen skips them. An unwrapped glow gets a hard ring; an unwrapped crease becomes a scar.

**Shapes that belong:** `cast.spl(points, True)` for soft closed forms, `cast.tube([(x,y,width),...], colour)` for limbs, handles and branches, `cast.el(...)` for ellipses, `cast.dark` and `cast.light` for a second tone. Two tones a surface, three at most.

**Light.** Light is separate from colour: return `((r,g,b), [(x,y,radius,strength,'#colour'), ...])` from `light()`. Night indoors is about `(.34,.38,.58)` with one cool glow at the window; a lamp is a warm glow of strength .3 to .6. Never paint a scene dark by hand.

**Lettering.** Margin note: a word in its own script, a title, a date, one dry small line. Kalam for Latin and Devanagari, Dhurjati for Telugu. For another script add an open-licence font, set `ink.FONT['xx']`, and look at one test line at full size before using it.

**New places.** Copy `terrace()` as the pattern: sky, far shapes in two close tones, the wall or parapet, the floor with perspective lines running to (600, about 300), then four or five things people own. Leave the middle of the floor empty: that is where people sit.

**Era and region.** Swap what gives it away: switches, calendars, vessels, saree drape, roof, vehicle, the tree outside. Ask when unsure. The rooms in the kit are a middle-class Telugu and Hyderabadi home of about 1975 to 1990; say so if the memory is from elsewhere, and redraw what is wrong.
