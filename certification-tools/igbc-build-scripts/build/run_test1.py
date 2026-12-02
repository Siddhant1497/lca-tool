import sys; sys.path.insert(0,'.')
import lib
lib.init()
import stage1, stage2
stage1.build_gv(); stage1.build_lists(); stage2.build_inputs()
lib.WB.save('t1.xlsx')
print(len(lib.NAMES))
