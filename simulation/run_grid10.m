%% PHAN 4 (bo sung) - CAU TRUC CO SO KHI DIEN AP LUOI THAY DOI +-10 % (198 V / 242 V)
%  Cung dien bien nhu run_part4.m (khoi dong, nhay tai 50 -> 100 -> 50 %), luoi hinh sin.
%  Ket qua: figures/sim4g_*.png, results_grid10.txt, results_grid10.mat
clear; clc;
here = fileparts(mfilename('fullpath'));
cd(here);
mdl = 'AR_cont';
cases = {'base_198', 'Cơ sở – lưới 198 V (−10%)', 198; ...
         'base_242', 'Cơ sở – lưới 242 V (+10%)', 242};
fid = fopen(fullfile(here, 'results_grid10.txt'), 'w', 'n', 'UTF-8');
fprintf(fid, 'PHAN 4 - CAU TRUC CO SO, DIEN AP LUOI +-10 %% - %s\n', datestr(now, 'yyyy-mm-dd HH:MM'));
R = struct(); S = struct();
for c = 1:size(cases, 1)
    o = struct('name', cases{c, 1}, 'label', cases{c, 2}, 'h', [0 0 0], 'sw_notch', 0, 'sw_ff', 0, ...
               'Tov', 0.025, 'plot', true, 'U_grid', cases{c, 3});
    [R.(o.name), S.(o.name)] = run_case(mdl, o, fid, 'sim4g_');
end
fclose(fid);
save(fullfile(here, 'results_grid10.mat'), 'R', 'S', '-v7.3');
type(fullfile(here, 'results_grid10.txt'));
