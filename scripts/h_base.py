from plant import *
import b_home as b
C = [("full", "auto", "clock", "prices", True), ("full", "comfort", "clock", "prices", True), ("full", "comfort", "clock", "prices", False), ("full", "auto", "clock", "prices", False)]
print("RESULT H", os.path.basename(os.getcwd()), C[int(sys.argv[1])], "|", run(b.one(*C[int(sys.argv[1])])))
