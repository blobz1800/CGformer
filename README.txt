CGformer v7 - tiny chatbot for the Casio fx-CG100

INSTALL: copy these 5 files to the calculator (top level, not in a folder),
replacing the old ones:  cgformer.py  cgf1.py  cgf2.py  cgf3.py  cgformerw.py
Then in the Python Shell type:  from cgformer import *

BIG BRAIN (optional): replace cgformerw.py with the one in big_brain/.
It is wider (213k parameters vs 147k), about 1.5x slower and needs ~65 KB more
memory. Same accuracy in testing, slightly different wording. If you get a
MemoryError or it's too slow, go back to the standard cgformerw.py.

source/ is the training code; it stays on your computer.
