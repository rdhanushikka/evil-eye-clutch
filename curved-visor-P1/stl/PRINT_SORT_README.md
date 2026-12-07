# STL print-color folders

These categorized folders contain convenience copies. The original STL files remain directly inside this directory so existing CAD scripts and package paths keep working.

- `PRINTED/`: parts you said you have already printed.
- `WHITE_TO_PRINT/`: visible exterior parts and the mesh-forming tool, assumed white filament for the prototype; the visible front/eye details can be painted after printing.
- `BLUE_TO_PRINT/`: the eye insert plus hidden internal structure: eye bridge, opaque eye backing, controller cradle, servo cradle, and horn adapter. These hidden pieces can be printed blue on a second machine while the exterior parts print on the first.

`eye_insert.stl` is one single-piece eye insert. Printing it blue gives the entire insert a blue base; paint the white, turquoise, and dark pupil details afterward, or use a color-assignment workflow. The visor cage may need reorientation and supports in Bambu Studio; do not print it if the slicer still flags floating regions.
