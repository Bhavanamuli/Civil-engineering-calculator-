# CivilCalc — No JavaScript Version

## Stack
- HTML + Jinja templates
- CSS
- Python 3 + Flask
- No JavaScript

## Setup
1. Install Python 3.
2. Open a terminal in this folder.
3. Install Flask:
   `python -m pip install Flask`
4. Start the server:
   `python app.py`
5. Open the local URL shown in the terminal, usually `http://127.0.0.1:5000`.

Each calculator uses a normal HTML form. Submitting the form sends the values to Flask, Python calculates the result, and the page reloads with the result.

## Included calculators
- Concrete quantity estimate
- Brickwork estimate
- Plastering estimate
- Reinforcement steel weight
- Unit converter

## Engineering disclaimer
These are preliminary educational quantity estimates only. Confirm local standards, assumptions, product specifications, site dimensions, and design requirements before construction. Not a substitute for structural design or a qualified civil engineer's review.

## Note on unit conversion
The converter uses separate unit sets for length, area and volume. The HTML form currently shows length units in the unit selectors. For area or volume conversion, change the `source` and `target` options in `templates/index.html` to the corresponding squared or cubed units listed in `app.py`. A future enhancement can make the choices switch automatically, but that interaction normally requires JavaScript.
