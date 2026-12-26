"""Lesson 2 - Variables and types. A name keeps a value so that you can use it again."""
material = "PLA"            # str: text
layers = 125                # int: whole number
layer_height = 0.2          # float: number with a decimal point
watertight = True           # bool: True or False

height = layers * layer_height
print(f"{material} part, {height:.1f} mm tall, watertight: {watertight}")
print(type(layers), type(layer_height))
