%% BAN v7 - THEO BAI GIANG: PI ap gan cuc (xi = 0,707, fn = 4,5 Hz), bo dieu khien so toan bo Tustin
%  Cau truc (Control of DC_AC, Hinh 5.1): PI ap -> x sin -> PR -> u_s* -> chia u_dc -> PWM don cuc
%  Phan 4 (AR_cont.slx):    luoi 220 V, luoi co hai 3/5/7, luoi 198 V, luoi 242 V
%  Phan 5 (AR_digital.slx): PI ap, PR, SOGI, PI PLL, NCO deu roi rac hoa Tustin (dsp_isr.m)
%  Ket qua: figures/sim4c_*.png, figures/sim5c_*.png, results_v7.txt, results_v7.mat
clear; clc;
here = fileparts(mfilename('fullpath'));
cd(here);
if ~exist(fullfile(here, 'AR_cont.slx'), 'file'), build_model('cont'); end
if ~exist(fullfile(here, 'AR_digital.slx'), 'file'), build_model('dsp'); end
hH = [0.05 0.04 0.03];
fn_v = 4.5;
fid = fopen(fullfile(here, 'results_v7.txt'), 'w', 'n', 'UTF-8');
fprintf(fid, 'BAN v7 - PI AP GAN CUC (xi = 0,707, fn = %.1f Hz), DIEU KHIEN SO TUSTIN - %s\n', fn_v, datestr(now, 'yyyy-mm-dd HH:MM'));
R = struct(); S = struct();

c4 = {'c_ideal', 'lưới 220 V',              [0 0 0], 220; ...
      'c_harm',  'lưới có hài bậc 3, 5, 7', hH,      220; ...
      'c_198',   'lưới 198 V (−10%)',       [0 0 0], 198; ...
      'c_242',   'lưới 242 V (+10%)',       [0 0 0], 242};
for c = 1:size(c4, 1)
    o = struct('name', c4{c, 1}, 'label', c4{c, 2}, 'h', c4{c, 3}, 'sw_notch', 0, 'sw_ff', 0, 'fn_v', fn_v, ...
               'plot', true, 'U_grid', c4{c, 4});
    [R.(o.name), S.(o.name)] = run_case('AR_cont', o, fid, 'sim4c_');
end

c5 = {'d_ideal', 'điều khiển số (Tustin), lưới 220 V',              [0 0 0], true,  1; ...
      'd_harm',  'điều khiển số (Tustin), lưới có hài bậc 3, 5, 7', hH,      true,  1; ...
      'd_noadc', 'số, không lượng tử ADC – lưới có hài',            hH,      false, 1e-6};
for c = 1:size(c5, 1)
    o = struct('name', c5{c, 1}, 'label', c5{c, 2}, 'h', c5{c, 3}, 'sw_notch', 0, 'sw_ff', 0, 'fn_v', fn_v, ...
               'plot', c5{c, 4}, 'q_adc', c5{c, 5});
    [R.(o.name), S.(o.name)] = run_case('AR_digital', o, fid, 'sim5c_');
end
fclose(fid);
save(fullfile(here, 'results_v7.mat'), 'R', 'S', '-v7.3');

compare_plots('sim5c_', S, R, {'c_ideal', 'd_ideal'}, {'c_harm', 'd_harm'}, ...
              {'liên tục', 'số', 'Liên tục (Phần 4)', 'Số (DSP Tustin, T_s = 50 µs)'});
type(fullfile(here, 'results_v7.txt'));
