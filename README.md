# protein-ligand-complex
 
Build protein-ligand complex PDB files by merging a macromolecule PDB with every ligand PDB in a folder. Useful for preparing docked poses for visualization or interaction diagrams (Discovery Studio, LigPlot+, PyMOL, etc.).
 
For each ligand file, the script writes one complex file:
 
```
ATOM ...      <- macromolecule
TER           <- added after the macromolecule
HETATM ...    <- ligand
CONECT ...    <- ligand
MASTER ...    <- ligand
END
```
 
## Requirements
 
- Python 3.8 or newer (standard library only, no `pip install` needed)
## Usage
 
```bash
python make_complex.py <protein.pdb> <ligand_dir> [-o OUTPUT_DIR] [--no-renumber]
```
 
Examples:
 
```bash
# Ligand PDBs in ./ligands, results in ./complexes
python make_complex.py protein.pdb ligands
 
# Custom output folder
python make_complex.py protein.pdb ligands -o my_complexes
 
# Windows paths with spaces
python make_complex.py "D:\Docking\3NT1 apo chain A.pdb" "D:\Docking\best_pose_pdb" -o "D:\Docking\Protein Ligand Complex"
```
 
### Output
 
One file per ligand, named `<protein>_<ligand>.pdb`, e.g. `protein_ligand1.pdb`. Ligand files with no `HETATM` lines are skipped and reported.
 
## What the script does
 
1. Reads the macromolecule file, removes the trailing `END` and makes sure the molecule ends with a `TER` record.
2. Reads the `HETATM`, `CONECT` and `MASTER` lines from each ligand PDB.
3. Writes protein + `TER` + ligand lines + `END` to a new file in the output folder.
## Atom renumbering
 
Ligand PDBs made by Open Babel number their atoms from 1, which collides with the protein's atom serials. By default the script shifts the ligand's `HETATM` serial numbers and the atom numbers in its `CONECT` records so they continue after the protein's last atom. Use `--no-renumber` to copy the ligand lines exactly as they are.
 
## Limitations
 
- The `MASTER` line is copied unchanged, so its counts describe the ligand alone, not the whole complex. Most viewers ignore it.
- Only `HETATM`, `CONECT` and `MASTER` lines are taken from the ligand files; other records (e.g. `REMARK`, `COMPND`) are dropped.
- Serial numbers are written in the fixed-width PDB format, so a complex with more than 99,999 atoms will not renumber correctly.
