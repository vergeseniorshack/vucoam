# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
from ase.io import read, write

atoms = read("LiF_vr.out", index=-1)
print(len(atoms), atoms.get_chemical_formula(), atoms.cell.lengths())

supercell = atoms.repeat((2, 2, 2))
print(len(supercell), supercell.get_chemical_formula())

write("LiF_supercell16.cif", supercell)   # save the 16-atom supercell first

print(supercell.get_chemical_symbols())
del supercell[2]            # neighbouring Li -> endpoint 2 vacancy
print(len(supercell), supercell.get_chemical_formula())
write("LiF_vacancy2.cif", supercell)
write("LiF_vacancy2.in", supercell, format="espresso-in",
      pseudopotentials={"Li": "li_pbesol_v1.4.uspp.F.UPF",
                        "F": "f_pbesol_v1.4.uspp.F.UPF"})