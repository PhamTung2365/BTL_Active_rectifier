%% VE LAI CAC HINH v8 TU results_v8.mat (khong chay lai mo phong)
here = fileparts(mfilename('fullpath')); cd(here);
run('params_sim.m');
load('results_v8.mat', 'R', 'S');
lab = struct('c_ideal', 'lưới 220 V', 'c_harm', 'lưới có hài', 'c_198', 'lưới 198 V', 'c_242', 'lưới 242 V', ...
             'd_ideal', 'số, lưới 220 V', 'd_harm', 'số, lưới có hài');
for n = fieldnames(lab)'
    nm = n{1}; pre = 'sim4d_'; if nm(1) == 'd', pre = 'sim5d_'; end
    scope_plots([pre nm], lab.(nm), S.(nm), R.(nm), S.(nm).W, t_en, t_up, t_down, Vdc);
end
scope_compare('sim5d_', S, R, {'c_ideal', 'd_ideal'}, {'c_harm', 'd_harm'});
disp('replot xong');
