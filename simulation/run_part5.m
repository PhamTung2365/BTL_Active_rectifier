%% PHAN 5 - MO PHONG BO DIEU KHIEN SO TREN DSP (AR_digital.slx, dsp_isr.m)
%  ADC 12 bit lay mau tai day bo dem PWM, ngat T_s = 50 us, thuat toan float32 da chuan hoa (pu),
%  thanh ghi so sanh nap o chu ky sau (tre tinh toan z^-1), PWM 16 bit (TBPRD = 2500).
%  Cung kich ban luoi / tai nhu Phan 4 (van IGBT/diode mac dinh).
%  Truc chinh: so hoa CAU TRUC CO SO (theo bai giang, T_ov = 25 ms, khong Notch / FF):
%    (1) so <-> lien tuc (Phan 4, results_part4.mat);
%    (2) cac lua chon khi so hoa: PR hai tich phan / Tustin, bu tre theta_d, luong tu ADC, SOGI Tustin / Euler.
%  Mo rong: so hoa cau truc cai tien (Notch + feedforward e_n, T_ov = 15 ms).
%  Ket qua: figures/sim5_*.png, results_part5.txt, results_part5.mat
clear; clc;
here = fileparts(mfilename('fullpath'));
cd(here);
mdl = 'AR_digital';
if ~exist(fullfile(here, [mdl '.slx']), 'file'), build_model('dsp'); end

hH = [0.05 0.04 0.03];
%        ten              nhan                                                [h3 h5 h7] notch ff  T_ov  ve hinh  PR theta_d ADC  SOGI
cases = {'dsp_base_ideal', 'Số, cơ sở – lưới lý tưởng',                       [0 0 0], 0, 0, 0.025, true,  1, 1, 1,    1; ...
         'dsp_base_harm',  'Số, cơ sở – lưới có hài 3, 5, 7',                 hH,      0, 0, 0.025, true,  1, 1, 1,    1; ...
         'dsp_tustin',     'Số, cơ sở, PR Tustin – lưới có hài',              hH,      0, 0, 0.025, false, 2, 1, 1,    1; ...
         'dsp_nothd',      'Số, cơ sở, không bù trễ – lưới có hài',           hH,      0, 0, 0.025, false, 1, 0, 1,    1; ...
         'dsp_noadc',      'Số, cơ sở, không lượng tử ADC – lưới có hài',     hH,      0, 0, 0.025, false, 1, 1, 1e-6, 1; ...
         'dsp_sogi_euler', 'Số, cơ sở, SOGI Euler – lưới có hài',             hH,      0, 0, 0.025, false, 1, 1, 1,    2; ...
         'dsp_imp_ideal',  'Số, cải tiến – lưới lý tưởng',                    [0 0 0], 1, 1, 0.015, false, 1, 1, 1,    1; ...
         'dsp_imp_harm',   'Số, cải tiến – lưới có hài 3, 5, 7',              hH,      1, 1, 0.015, false, 1, 1, 1,    1};

fid = fopen(fullfile(here, 'results_part5.txt'), 'w', 'n', 'UTF-8');
fprintf(fid, 'PHAN 5 - KET QUA MO PHONG BO DIEU KHIEN SO (DSP, T_s = 50 us) - %s\n', datestr(now, 'yyyy-mm-dd HH:MM'));
R = struct(); S = struct();
for c = 1:size(cases, 1)
    o = cell2struct(cases(c, :), {'name', 'label', 'h', 'sw_notch', 'sw_ff', 'Tov', 'plot', ...
                                  'pr_method', 'sw_thd', 'q_adc', 'sogi_method'}, 2);
    [R.(o.name), S.(o.name)] = run_case(mdl, o, fid, 'sim5_');
end
fclose(fid);
save(fullfile(here, 'results_part5.mat'), 'R', 'S', '-v7.3');

% (1) So voi bo dieu khien lien tuc (Phan 4), cau truc co so
P4 = load(fullfile(here, 'results_part4.mat'));
SC = struct('c_ideal', P4.S.base_ideal, 'd_ideal', S.dsp_base_ideal, 'c_harm', P4.S.base_harm, 'd_harm', S.dsp_base_harm);
RC = struct('c_ideal', P4.R.base_ideal, 'd_ideal', R.dsp_base_ideal, 'c_harm', P4.R.base_harm, 'd_harm', R.dsp_base_harm);
compare_plots('sim5_', SC, RC, {'c_ideal', 'd_ideal'}, {'c_harm', 'd_harm'}, ...
              {'liên tục', 'số', 'Liên tục (Phần 4)', 'Số (DSP, T_s = 50 µs)'});
% (2) Mo rong: co so <-> cai tien, deu la bo dieu khien so
compare_plots('sim5x_', S, R, {'dsp_base_ideal', 'dsp_imp_ideal'}, {'dsp_base_harm', 'dsp_imp_harm'});
type(fullfile(here, 'results_part5.txt'));
