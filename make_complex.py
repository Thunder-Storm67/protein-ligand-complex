#!/usr/bin/env python3
"""
make_complex.py
 
Build protein-ligand complex PDB files by merging a macromolecule PDB with each
ligand PDB in a folder.
 
For every ligand the output file contains:
    ATOM ...      (macromolecule)
    TER
    HETATM ...    (ligand)
    CONECT ...    (ligand)
    MASTER ...    (ligand)
    END
"""
 
import argparse
import sys
from pathlib import Path
 
 
def read_protein(path):
    """Return (lines, last_atom_serial) with trailing END removed and a TER ensured."""
    with open(path, errors="ignore") as f:
        lines = [line.rstrip("\r\n") for line in f]
 
    # drop trailing blank lines and END
    while lines and lines[-1].strip() in ("", "END"):
        lines.pop()
 
    # make sure the macromolecule is closed with a TER
    if not lines or not lines[-1].startswith("TER"):
        lines.append("TER")
 
    # highest atom serial number in the protein
    last_serial = 0
    for line in lines:
        if line.startswith(("ATOM", "HETATM")):
            try:
                last_serial = max(last_serial, int(line[6:11]))
            except ValueError:
                pass
    return lines, last_serial
 
 
def shift_serial(text, offset):
    """Shift a 5-character serial-number field, keeping blank fields blank."""
    if not text.strip():
        return text
    return f"{int(text) + offset:5d}"
 
 
def read_ligand(path, offset):
    """Return the HETATM, CONECT and MASTER lines of a ligand PDB, optionally renumbered."""
    out = []
    with open(path, errors="ignore") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("HETATM"):
                if offset:
                    line = line[:6] + shift_serial(line[6:11], offset) + line[11:]
                out.append(line)
            elif line.startswith("CONECT"):
                if offset:
                    fields = [line[i:i + 5] for i in range(6, len(line), 5)]
                    line = "CONECT" + "".join(shift_serial(x, offset) for x in fields)
                out.append(line)
            elif line.startswith("MASTER"):
                out.append(line)
    return out
 
 
def main():
    parser = argparse.ArgumentParser(
        description="Merge a macromolecule PDB with each ligand PDB in a folder "
                    "to create protein-ligand complex files."
    )
    parser.add_argument("protein", type=Path, help="macromolecule PDB file")
    parser.add_argument("ligand_dir", type=Path, help="folder containing ligand PDB files")
    parser.add_argument("-o", "--output-dir", type=Path, default=Path("complexes"),
                        help="output folder (default: ./complexes)")
    parser.add_argument("--no-renumber", action="store_true",
                        help="copy ligand atom serials and CONECT records unchanged "
                             "(default: shift them to continue after the protein's last atom)")
    args = parser.parse_args()
 
    if not args.protein.is_file():
        sys.exit(f"Error: protein file not found: {args.protein}")
    if not args.ligand_dir.is_dir():
        sys.exit(f"Error: ligand folder not found: {args.ligand_dir}")
 
    ligands = sorted(args.ligand_dir.glob("*.pdb"))
    if not ligands:
        sys.exit(f"No .pdb files found in {args.ligand_dir}")
 
    args.output_dir.mkdir(parents=True, exist_ok=True)
 
    protein_lines, last_serial = read_protein(args.protein)
    offset = 0 if args.no_renumber else last_serial
 
    ok = skipped = 0
    for lig in ligands:
        ligand_lines = read_ligand(lig, offset)
        if not any(line.startswith("HETATM") for line in ligand_lines):
            print(f"[skip] {lig.stem}: no HETATM lines found")
            skipped += 1
            continue
 
        out_path = args.output_dir / f"{args.protein.stem}_{lig.stem}.pdb"
        with open(out_path, "w") as out:
            out.write("\n".join(protein_lines + ligand_lines + ["END"]) + "\n")
        print(f"[ok]   {out_path}")
        ok += 1
 
    print(f"\nDone. {ok} complexes written, {skipped} skipped. Output in: {args.output_dir}")
 
 
if __name__ == "__main__":
    main()
 
