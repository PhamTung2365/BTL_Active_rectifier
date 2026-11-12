%% XUAT HINH SO DO SIMULINK (dung cho slide / bao cao)
%  export_model_png('AR_cont', 'sim4_')  ->  figures/sim4_model_*.png
function export_model_png(mdl, prefix)
if nargin < 1, mdl = 'AR_cont'; end
if nargin < 2, prefix = 'sim4_'; end
here = fileparts(mfilename('fullpath')); cd(here);
run('params_sim.m'); load_system(mdl);
L = {'', 'top'; '/H-Bridge', 'power'; '/AC_DC CONTROLLER', 'ctrl'; '/AC_DC CONTROLLER/SOGI-PLL', 'pll'; ...
     '/AC_DC CONTROLLER/Cctrl', 'cctrl'; '/AC_DC CONTROLLER/Vctrl', 'vctrl'; '/AC_DC CONTROLLER/Unipolar PWM', 'pwm'; ...
     '/AC_DC CONTROLLER/Notch 100 Hz', 'notch'; '/AC_DC CONTROLLER/ePWM 16 bit', 'epwm'};
for k = 1:size(L, 1)
    if getSimulinkBlockHandle([mdl L{k, 1}]) == -1 && ~isempty(L{k, 1}), continue; end   % khong co trong mo hinh nay
    print(['-s' mdl L{k, 1}], '-dpng', '-r200', fullfile(here, 'figures', [prefix 'model_' L{k, 2} '.png']));
end
close_system(mdl, 0);
end
