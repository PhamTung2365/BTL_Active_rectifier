%% BAN v5 - CAU TRUC CHINH: loc Notch 100 Hz tren u_dc + feedforward e_n, T_ov = 15 ms
%  Phan 4 (AR_cont.slx):   luoi 220 V, luoi co hai 3/5/7, luoi 198 V, luoi 242 V
%  Phan 5 (AR_digital.slx): so hoa cung cau truc; cac lua chon khi so hoa (PR Tustin, bo bu tre,
%                           bo luong tu ADC, SOGI Euler) tren luoi co hai
%  Ket qua: figures/sim4m_*.png, figures/sim5m_*.png, results_main.txt, results_main.mat
clear; clc;
here = fileparts(mfilename('fullpath'));
cd(here);
if ~exist(fullfile(here, 'AR_cont.slx'), 'file'), build_model('cont'); end
if ~exist(fullfile(here, 'AR_digital.slx'), 'file'), build_model('dsp'); end
hH = [0.05 0.04 0.03];
fid = fopen(fullfile(here, 'results_main.txt'), 'w', 'n', 'UTF-8');
fprintf(fid, 'BAN v5 - CAU TRUC CHINH (NOTCH 100 Hz + FEEDFORWARD e_n, T_ov = 15 ms) - %s\n', datestr(now, 'yyyy-mm-dd HH:MM'));
R = struct(); S = struct();

% ---- Phan 4: bo dieu khien lien tuc ----
c4 = {'c_ideal', 'lưới 220 V',              [0 0 0], 220; ...
      'c_harm',  'lưới có hài bậc 3, 5, 7', hH,      220; ...
      'c_198',   'lưới 198 V (−10%)',       [0 0 0], 198; ...
      'c_242',   'lưới 242 V (+10%)',       [0 0 0], 242};
for c = 1:size(c4, 1)
    o = struct('name', c4{c, 1}, 'label', c4{c, 2}, 'h', c4{c, 3}, 'sw_notch', 1, 'sw_ff', 1, 'Tov', 0.015, ...
               'plot', true, 'U_grid', c4{c, 4});
    [R.(o.name), S.(o.name)] = run_case('AR_cont', o, fid, 'sim4m_');
end

% ---- Phan 5: bo dieu khien so ----
%      ten            nhan                                        [h]      ve     PR thd ADC   SOGI
c5 = {'d_ideal',      'điều khiển số, lưới 220 V',                [0 0 0], true,  1, 1, 1,    1; ...
      'd_harm',       'điều khiển số, lưới có hài bậc 3, 5, 7',   hH,      true,  1, 1, 1,    1; ...
      'd_tustin',     'số, PR Tustin – lưới có hài',              hH,      false, 2, 1, 1,    1; ...
      'd_nothd',      'số, không bù trễ – lưới có hài',           hH,      false, 1, 0, 1,    1; ...
      'd_noadc',      'số, không lượng tử ADC – lưới có hài',     hH,      false, 1, 1, 1e-6, 1; ...
      'd_sogi_euler', 'số, SOGI Euler – lưới có hài',             hH,      false, 1, 1, 1,    2};
for c = 1:size(c5, 1)
    o = struct('name', c5{c, 1}, 'label', c5{c, 2}, 'h', c5{c, 3}, 'sw_notch', 1, 'sw_ff', 1, 'Tov', 0.015, ...
               'plot', c5{c, 4}, 'pr_method', c5{c, 5}, 'sw_thd', c5{c, 6}, 'q_adc', c5{c, 7}, 'sogi_method', c5{c, 8});
    [R.(o.name), S.(o.name)] = run_case('AR_digital', o, fid, 'sim5m_');
end
fclose(fid);
save(fullfile(here, 'results_main.mat'), 'R', 'S', '-v7.3');

% So <-> lien tuc (cung cau truc)
compare_plots('sim5m_', S, R, {'c_ideal', 'd_ideal'}, {'c_harm', 'd_harm'}, ...
              {'liên tục', 'số', 'Liên tục (Phần 4)', 'Số (DSP, T_s = 50 µs)'});
type(fullfile(here, 'results_main.txt'));
