@copy ..\clean-expanded.sfc patched.sfc > NUL
@..\ccscript13\ccc.exe --summary summary.txt --no-reset --start f00000 --end f0ffff -o patched.sfc newmap.ccs
@echo Done patching.