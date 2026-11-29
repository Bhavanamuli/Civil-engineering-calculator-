from flask import Flask, render_template, request
import math

app = Flask(__name__)

def num(name, default=0.0):
    value = request.form.get(name, str(default)).strip()
    try:
        result = float(value)
        if not math.isfinite(result):
            raise ValueError
        return result
    except ValueError:
        raise ValueError(f"Please enter a valid number for {name.replace('_', ' ')}.")

def positive(value, label, minimum=0):
    if value < minimum:
        raise ValueError(f"{label} must be at least {minimum}.")
    return value

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    calculator = request.values.get("calculator", "concrete")
    if calculator not in {"concrete", "brickwork", "plaster", "steel", "converter"}:
        calculator = "concrete"

    if request.method == "POST":
        try:
            if calculator == "concrete":
                length = positive(num("length"), "Length", 0.001)
                width = positive(num("width"), "Width", 0.001)
                depth = positive(num("depth"), "Thickness/depth", 0.001)
                waste = positive(num("waste", 5), "Wastage")
                if waste > 100:
                    raise ValueError("Wastage must not exceed 100%.")
                ratios = {"1:1.5:3": (1, 1.5, 3), "1:2:4": (1, 2, 4), "1:3:6": (1, 3, 6)}
                ratio = request.form.get("ratio", "1:2:4")
                if ratio not in ratios:
                    raise ValueError("Choose a valid concrete mix ratio.")
                wet = length * width * depth
                dry = wet * 1.54 * (1 + waste / 100)
                parts = ratios[ratio]
                total = sum(parts)
                result = {
                    "title": "Concrete estimate",
                    "items": [
                        ("Wet concrete volume", f"{wet:.3f}", "m³"),
                        ("Dry material volume", f"{dry:.3f}", "m³"),
                        ("Cement estimate", f"{dry * parts[0] / total * 1440 / 50:.1f}", "50 kg bags"),
                        ("Sand estimate", f"{dry * parts[1] / total:.3f}", "m³"),
                        ("Coarse aggregate", f"{dry * parts[2] / total:.3f}", "m³"),
                    ],
                    "note": "Assumes a dry-volume factor of 1.54 and cement density of 1,440 kg/m³. Nominal ratios are preliminary estimates, not a structural mix design."
                }

            elif calculator == "brickwork":
                length = positive(num("length"), "Wall length", 0.001)
                height = positive(num("height"), "Wall height", 0.001)
                thickness = num("thickness", 0.23)
                if thickness not in (0.115, 0.23, 0.345):
                    raise ValueError("Choose one of the listed wall thicknesses.")
                module_l = positive(num("brick_length", 0.20), "Brick module length", 0.001)
                module_h = positive(num("brick_height", 0.10), "Brick module height", 0.001)
                waste = positive(num("waste", 5), "Wastage")
                if waste > 100:
                    raise ValueError("Wastage must not exceed 100%.")
                wall = length * height * thickness
                count = wall / (module_l * module_h * 0.10)
                result = {
                    "title": "Brickwork estimate",
                    "items": [
                        ("Wall volume", f"{wall:.3f}", "m³"),
                        ("Brick count before wastage", f"{math.ceil(count):,}", "bricks"),
                        ("Estimated bricks with wastage", f"{math.ceil(count * (1 + waste / 100)):,}", "bricks"),
                    ],
                    "note": "Simplified estimate. Verify brick dimensions, mortar joints, wall bond, and deductions for openings."
                }

            elif calculator == "plaster":
                length = positive(num("length"), "Wall length", 0.001)
                height = positive(num("height"), "Wall height", 0.001)
                sides = request.form.get("sides", "2")
                if sides not in ("1", "2"):
                    raise ValueError("Choose one or two sides.")
                thickness = positive(num("plaster_thickness", 12), "Plaster thickness", 0.001)
                if thickness > 50:
                    raise ValueError("Plaster thickness must not exceed 50 mm in this estimator.")
                ratios = {"1:3": (1, 3), "1:4": (1, 4), "1:5": (1, 5), "1:6": (1, 6)}
                ratio = request.form.get("ratio", "1:4")
                if ratio not in ratios:
                    raise ValueError("Choose a valid mortar ratio.")
                area = length * height * int(sides)
                wet = area * thickness / 1000
                dry = wet * 1.33
                a, b = ratios[ratio]
                result = {
                    "title": "Plastering estimate",
                    "items": [
                        ("Plastering area", f"{area:.2f}", "m²"),
                        ("Wet mortar volume", f"{wet:.3f}", "m³"),
                        ("Cement estimate", f"{dry * a / (a + b) * 1440 / 50:.2f}", "50 kg bags"),
                        ("Sand estimate", f"{dry * b / (a + b):.3f}", "m³"),
                    ],
                    "note": "Assumes a dry-volume factor of 1.33. Openings are excluded; actual use depends on substrate and workmanship."
                }

            elif calculator == "steel":
                diameter = positive(num("diameter"), "Bar diameter", 0.001)
                length = positive(num("length"), "Bar length", 0.001)
                quantity = positive(num("quantity", 10), "Number of bars", 1)
                if not quantity.is_integer():
                    raise ValueError("Number of bars must be a whole number.")
                waste = positive(num("waste", 3), "Wastage")
                if waste > 100:
                    raise ValueError("Wastage must not exceed 100%.")
                unit = diameter * diameter / 162
                total = unit * length * int(quantity)
                final = total * (1 + waste / 100)
                result = {
                    "title": "Steel weight estimate",
                    "items": [
                        ("Theoretical unit weight", f"{unit:.3f}", "kg/m"),
                        ("Weight per bar", f"{unit * length:.2f}", "kg"),
                        ("Total weight", f"{total:.2f}", "kg"),
                        ("Total including wastage", f"{final:.2f}", "kg"),
                        ("Total including wastage", f"{final / 1000:.3f}", "tonnes"),
                    ],
                    "note": "Uses the common approximation d²/162 kg/m with diameter in millimetres. Confirm actual product specifications."
                }

            elif calculator == "converter":
                category = request.form.get("category", "length")
                units = {
                    "length": {"m": 1, "mm": 0.001, "cm": 0.01, "ft": 0.3048, "in": 0.0254},
                    "area": {"m²": 1, "mm²": 1e-6, "cm²": 1e-4, "ft²": 0.09290304, "in²": 0.00064516},
                    "volume": {"m³": 1, "mm³": 1e-9, "cm³": 1e-6, "ft³": 0.0283168466, "in³": 0.000016387064},
                }
                if category not in units:
                    raise ValueError("Choose a valid measurement category.")
                source = request.form.get("source", "")
                target = request.form.get("target", "")
                if source not in units[category] or target not in units[category]:
                    raise ValueError("Choose valid units from the selected measurement category.")
                value = positive(num("value"), "Value")
                converted = value * units[category][source] / units[category][target]
                result = {
                    "title": "Unit conversion",
                    "items": [
                        ("Original value", f"{value:,.8g}", source),
                        ("Converted value", f"{converted:,.8g}", target),
                    ],
                    "note": "Choose units from the same measurement category."
                }

        except ValueError as exc:
            error = str(exc)

    return render_template("index.html", calculator=calculator, result=result, error=error)

if __name__ == "__main__":
    app.run(debug=True)
