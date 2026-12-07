%% BAN v9 - MACH LUC LOC LCL (Li = 1 mH, Cf = 3,3 uF + Rd = 3,3 Ohm, Lg = 0,5 mH), PR (f_c = 500 Hz) + khu hai 3, 5, 7 (K_ir/k)
%  Ban so: vong dong + PLL moi T_s = 50 us, vong ap moi T_v = 1 ms (subsystem kich theo xung nhip)
%  Them kich ban NGHICH LUU: dong tai DC doi dau (i_t: 2,5 A -> -5 A) -> bo bien doi tra 2 kW ve luoi
%  Phan 4 (AR_cont.slx):    luoi 220 V, luoi co hai 3/5/7, luoi 198 V, luoi 242 V, nghich luu
%  Phan 5 (AR_digital.slx): luoi 220 V, luoi co hai, khong luong tu ADC, nghich luu
%  Ket qua: figures/sim9c_*.png, figures/sim9d_*.png, results_v9.txt, results_v9.mat
%  Chay: matlab -batch "cd simulation; run_v9"         (chi Phan 4: only = 'cont')
if ~exist('only', 'var'), only = 'all'; end
here = fileparts(mfilename('fullpath'));
cd(here);
build_model('cont'); build_model('dsp');
hH = [0.05 0.04 0.03];
fn_v = 4.5;
fid = fopen(fullfile(here, 'results_v9.txt'), 'w', 'n', 'UTF-8');
fprintf(fid, 'BAN v9 - LOC LCL, PR f_c = 500 Hz, PI AP xi = 0,707, fn = %.1f Hz - %s\n', fn_v, datestr(now, 'yyyy-mm-dd HH:MM'));
R = struct(); S = struct();
rev = struct('t_rev', 1.3, 'I_rev', -5, 't_end', 1.8);

c4 = {'c_ideal', 'lưới 220 V',              [0 0 0], 220, false; ...
      'c_rev',   'nghịch lưu, lưới 220 V',  [0 0 0], 220, true; ...
      'c_harm',  'lưới có hài bậc 3, 5, 7', hH,      220, false; ...
      'c_198',   'lưới 198 V (−10%)',       [0 0 0], 198, false; ...
      'c_242',   'lưới 242 V (+10%)',       [0 0 0], 242, false};
for c = 1:size(c4, 1)
    o = struct('name', c4{c, 1}, 'label', c4{c, 2}, 'h', c4{c, 3}, 'sw_notch', 0, 'sw_ff', 0, 'fn_v', fn_v, ...
               'plot', ~c4{c, 5}, 'U_grid', c4{c, 4});
    if c4{c, 5}, o = merge(o, rev); end
    [R.(o.name), S.(o.name)] = run_case('AR_cont', o, fid, 'sim9c_');
end
if ~strcmp(only, 'cont')
    c5 = {'d_ideal', 'điều khiển số (Tustin), lưới 220 V',              [0 0 0], true,  1,    false; ...
          'd_rev',   'điều khiển số, nghịch lưu, lưới 220 V',          [0 0 0], false, 1,    true; ...
          'd_harm',  'điều khiển số (Tustin), lưới có hài bậc 3, 5, 7', hH,      true,  1,    false; ...
          'd_noadc', 'số, không lượng tử ADC – lưới có hài',            hH,      false, 1e-6, false};
    for c = 1:size(c5, 1)
        o = struct('name', c5{c, 1}, 'label', c5{c, 2}, 'h', c5{c, 3}, 'sw_notch', 0, 'sw_ff', 0, 'fn_v', fn_v, ...
                   'plot', c5{c, 4}, 'q_adc', c5{c, 5});
        if c5{c, 6}, o = merge(o, rev); end
        [R.(o.name), S.(o.name)] = run_case('AR_digital', o, fid, 'sim9d_');
    end
end
fclose(fid);
save(fullfile(here, 'results_v9.mat'), 'R', 'S', '-v7.3');
plot_rev('sim9c_rev', S.c_rev, rev.t_rev, 'liên tục');
if isfield(S, 'd_rev'), plot_rev('sim9d_rev', S.d_rev, rev.t_rev, 'điều khiển số'); end
type(fullfile(here, 'results_v9.txt'));

function o = merge(o, a)
for f = fieldnames(a)', o.(f{1}) = a.(f{1}); end
end
