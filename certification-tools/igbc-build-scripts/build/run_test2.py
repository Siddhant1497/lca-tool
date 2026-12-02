import sys; sys.path.insert(0,'.')
import lib
lib.init()
import stage1, stage2, stage3
stage1.build_gv(); stage1.build_lists(); stage2.build_inputs()
for f in (stage3.sd_mr, stage3.sd1, stage3.sd2, stage3.sd3, stage3.sd4, stage3.sd5, stage3.sd6, stage3.sd78): f()
lib.WB.save('t2.xlsx')
