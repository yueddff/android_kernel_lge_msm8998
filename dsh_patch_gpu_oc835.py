# DSH: GPU 835MHz overclock (Adreno 540 / msm8998 v2)
# - clock-gpu-8998.c: add 835MHz to ftbl_gfx3d_clk_src_v2, raise gpu_pll0_pll fmax to 1670000500
# - msm8998-v2.dtsi: add 835MHz to gfxfreq speedbins, add pwrlevel 0 = 835MHz, initial-pwrlevel 7
import io, sys

CLK = 'drivers/clk/msm/clock-gpu-8998.c'
DTS = 'arch/arm/boot/dts/qcom/msm8998-v2.dtsi'

# ---- clock-gpu-8998.c ----
s = io.open(CLK, encoding='utf-8', errors='surrogateescape').read()
if '835000000' in s:
    print('clock: already patched')
else:
    old = '\tF_SLEW( 710000000, 1420000000, gpu_pll0_pll_out_even,    1, 0, 0),\n'
    if old not in s:
        sys.exit('clock anchor (710MHz) not found')
    s = s.replace(old, old + '\tF_SLEW( 835000000, 1670000000, gpu_pll0_pll_out_even,    1, 0, 0),\n', 1)
    i = s.find('static void msm_gfxcc_8998_v2_fixup')
    if i < 0:
        sys.exit('v2 fixup not found')
    old2 = 'gpu_pll0_pll.c.fmax[VDD_DIG_MIN] = 1420000500;'
    j = s.find(old2, i)
    if j < 0:
        sys.exit('v2 fixup fmax line not found')
    s = s[:j] + 'gpu_pll0_pll.c.fmax[VDD_DIG_MIN] = 1670000500;' + s[j+len(old2):]
    io.open(CLK, 'w', encoding='utf-8', errors='surrogateescape', newline='\n').write(s)
    print('PATCHED clock-gpu-8998.c: +835MHz, PLL fmax 1670000500')

# ---- msm8998-v2.dtsi ----
d = io.open(DTS, encoding='utf-8', errors='surrogateescape').read()
if '835000000' in d:
    print('dtsi: already patched')
else:
    old = '\t\t< 710000000 8 RPM_SMD_REGULATOR_LEVEL_TURBO >;'
    if old not in d:
        sys.exit('dtsi anchor speedbin0 not found')
    d = d.replace(old, '\t\t< 710000000 8 RPM_SMD_REGULATOR_LEVEL_TURBO >,\n\t\t< 835000000 8 RPM_SMD_REGULATOR_LEVEL_TURBO >;', 1)
    old = '\t\t< 710000000 RPM_SMD_REGULATOR_LEVEL_TURBO >;'
    if old not in d:
        sys.exit('dtsi anchor mx-speedbin0 not found')
    d = d.replace(old, '\t\t< 710000000 RPM_SMD_REGULATOR_LEVEL_TURBO >,\n\t\t< 835000000 RPM_SMD_REGULATOR_LEVEL_TURBO >;', 1)
    old = 'qcom,initial-pwrlevel = <6>;'
    if old not in d:
        sys.exit('dtsi anchor initial-pwrlevel not found')
    d = d.replace(old, 'qcom,initial-pwrlevel = <7>;', 1)
    start = d.find('\tqcom,gpu-pwrlevels {')
    if start < 0:
        sys.exit('pwrlevels block not found')
    end = d.find('\n\t};\n', start)
    if end < 0:
        sys.exit('pwrlevels block end not found')
    end += len('\n\t};\n')
    levels = [
        (0, 835000000, 12, 12, 12),
        (1, 710000000, 12, 12, 12),
        (2, 670000000, 12, 11, 12),
        (3, 596000000, 11, 9, 12),
        (4, 515000000, 11, 9, 12),
        (5, 414000000, 9, 8, 11),
        (6, 342000000, 8, 5, 9),
        (7, 257000000, 5, 3, 8),
        (8, 27000000, 0, 0, 0),
    ]
    b = []
    b.append('\tqcom,gpu-pwrlevels {')
    b.append('\t\t#address-cells = <1>;')
    b.append('\t\t#size-cells = <0>;')
    b.append('')
    b.append('\t\tcompatible = "qcom,gpu-pwrlevels";')
    b.append('')
    for idx, freq, bf, bmin, bmax in levels:
        b.append('\t\tqcom,gpu-pwrlevel@%d {' % idx)
        b.append('\t\t\treg = <%d>;' % idx)
        b.append('\t\t\tqcom,gpu-freq = <%d>;' % freq)
        b.append('\t\t\tqcom,bus-freq = <%d>;' % bf)
        b.append('\t\t\tqcom,bus-min = <%d>;' % bmin)
        b.append('\t\t\tqcom,bus-max = <%d>;' % bmax)
        b.append('\t\t};')
        b.append('')
    b[-1] = '\t};'
    d = d[:start] + '\n'.join(b) + '\n' + d[end:]
    io.open(DTS, 'w', encoding='utf-8', errors='surrogateescape', newline='\n').write(d)
    print('PATCHED msm8998-v2.dtsi: +835MHz speedbin/pwrlevel, initial-pwrlevel=7')
print('OK: GPU 835MHz OC patch applied')
