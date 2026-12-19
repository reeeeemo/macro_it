# MacroIt!

This is a small extension for Blender (v4.2.23 -> v5.3.1) that allows a user to define custom keyboard commands (macros) for an operator or a sequence of operators.

## How to Create/Remove Macros
Press "N" while hovering over the 3D Viewport to open the sidebar, then navigate to the **MacroIt** tab to find every operation searchable (case-insensitive), the current sequence of operations, and current macros.

A textbox exists for naming the macro, while the button to the right will wait until a key is pressed (shift+d, d, shift+alt+ctrl+d, etc.). Then a macro can be added. The image below showcases the entire tab while the red box is the name, bind button & add macro button.

Macros/Current operations/Operations can be added with the *+* button and Macros/Current operations are deleted with the *X* beside their name. The arrow buttons can reorder current operations to bind in the sequence.

Macros are automatically saved locally and remain available across Blender sessions!

![MacroIt sidebar](./graphics/example1.png)

## Limitations
- Duplicate shortcuts within MacroIt are prevented. 
- Conflicts with existing Blender shortcuts are not detected
- Operators use their default arguments (interactive such as loop cuts, extrusion will stop the sequence) 
- **Interactivity is a future update**.