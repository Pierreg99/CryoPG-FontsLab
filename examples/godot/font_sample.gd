extends Label

# Put a licensed TTF/OTF at res://fonts/sample.ttf.
func _ready() -> void:
    var font = load("res://fonts/sample.ttf") as Font
    if font != null:
        add_theme_font_override("font", font)
    text = "CryoPG FontsLab"
