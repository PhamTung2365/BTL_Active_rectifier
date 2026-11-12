%% PHAN 4 - MO PHONG VOI BO DIEU KHIEN LIEN TUC (AR_cont.slx)
%  Mach luc: khoi IGBT/diode de mac dinh (Ron = 1 mOhm, Vf = 0), khong thoi gian chet (params_sim.m)
%  Kich ban luoi: (1) ly tuong; (2) co song hai bac 3, 5, 7 (5/4/3 %, THD_e = 7,1 %)
%  Cau truc: "base" = theo bai giang (T_ov = 25 ms); "imp" = them Notch 100 Hz + feedforward e_n
%            (T_ov = 15 ms); cac bien the trung gian chi tinh chi tieu.
%  Dien bien: t = 0..0,1 s cau diode (PWM khoa, PLL bat pha) -> t_en = 0,1 s cho phep dieu khien,
%  u_dc* doc 311 -> 400 V trong 0,15 s -> t = 0,6 s tai 50 -> 100 % -> t = 1,0 s 100 -> 50 %.
%  Ket qua: figures/sim4_*.png, results_part4.txt, results_part4.mat
clear; clc;
here = fileparts(mfilename('fullpath'));
cd(here);
mdl = 'AR_cont';
if ~exist(fullfile(here, [mdl '.slx']), 'file'), build_model('cont'); end
if ~exist(fullfile(here, 'figures'), 'dir'), mkdir(fullfile(here, 'figures')); end

hH = [0.05 0.04 0.03];
%        ten            nhan                                          [h3 h5 h7] sw_notch sw_ff T_ov  ve hinh
cases = {'base_ideal',  'Cơ sở – lưới lý tưởng',                        [0 0 0], 0, 0, 0.025, true; ...
         'base_harm',   'Cơ sở – lưới có hài 3, 5, 7',                  hH,      0, 0, 0.025, true; ...
         'base_Tov15',  'Cơ sở, T_{ov} = 15 ms – lưới lý tưởng',        [0 0 0], 0, 0, 0.015, false; ...
         'notch_harm',  'Chỉ Notch (T_{ov} = 15 ms) – lưới có hài',     hH,      1, 0, 0.015, false; ...
         'ff_harm',     'Chỉ feedforward e_n – lưới có hài',            hH,      0, 1, 0.025, false; ...
         'imp_ideal',   'Cải tiến – lưới lý tưởng',                     [0 0 0], 1, 1, 0.015, true; ...
         'imp_harm',    'Cải tiến – lưới có hài 3, 5, 7',               hH,      1, 1, 0.015, true};

fid = fopen(fullfile(here, 'results_part4.txt'), 'w', 'n', 'UTF-8');
fprintf(fid, 'PHAN 4 - KET QUA MO PHONG (BO DIEU KHIEN LIEN TUC, VAN IGBT/DIODE MAC DINH) - %s\n', datestr(now, 'yyyy-mm-dd HH:MM'));
R = struct(); S = struct();
for c = 1:size(cases, 1)
    o = cell2struct(cases(c, :), {'name', 'label', 'h', 'sw_notch', 'sw_ff', 'Tov', 'plot'}, 2);
    [R.(o.name), S.(o.name)] = run_case(mdl, o, fid, 'sim4_');
end
fclose(fid);
save(fullfile(here, 'results_part4.mat'), 'R', 'S', '-v7.3');   % S: dang song (de ve lai bang compare_plots)
compare_plots('sim4_', S, R, {'base_ideal', 'imp_ideal'}, {'base_harm', 'imp_harm'});
type(fullfile(here, 'results_part4.txt'));
