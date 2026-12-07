%% VE BODE CAC MACH VONG BANG MATLAB (Control System Toolbox), KIEU MAC DINH CUA bode/margin
%  Thay cho hinh matplotlib: fig_current_loop_bode.png, fig_voltage_loop_bode.png, fig5_current_loop_z.png
%  Chay: matlab -batch "cd design; bode_matlab"
here = fileparts(mfilename('fullpath'));
run(fullfile(here, '..', 'simulation', 'params_sim.m'));
fig = fullfile(here, 'figures');
s = tf('s');
Giv  = 1/(L*s + rL);
Gpr  = tf(num_PRc, den_PRc);                       % PR khong ly tuong (wrc = pi)
Gdt  = Giv*exp(-Td*s);
opt = bodeoptions; opt.FreqUnits = 'Hz'; opt.Grid = 'on'; opt.PhaseWrapping = 'off';
opt.Title.String = ''; opt.XLabel.String = 'Tần số'; opt.YLabel.String = {'Biên độ', 'Pha'};

% 1) Vong dong dien: khong tre va co tre 1,5Ts
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1000 760]);
opt.XLim = [10 1e5];
[~, pm0, ~, wc0] = margin(Gpr*Giv); [gm1, pm1, wg1, wc1] = margin(Gpr*Gdt);
red = [0.85 0.325 0.098];                         % chi ve truong hop co tre (mau cam do)
bode_draw(f, {Gpr*Gdt}, 2*pi*logspace(1, 4, 3000), {'G_{PR}G_{iv}e^{-sT_d} (trễ 1,5T_s)'}, ...
  sprintf('Vòng dòng điện (trễ 1,5T_s): f_c = %.0f Hz; PM = %.1f°; GM = %.1f dB', wc1/2/pi, pm1, 20*log10(gm1)), red);
annotate_margins(f, wc1/2/pi, pm1, wg1/2/pi, 20*log10(gm1));
drawnow; exportgraphics(f, fullfile(fig, 'fig_current_loop_bode.png'), 'Resolution', 150); close(f);

% 2) Vong dien ap: PI . Kv/s (tai nguon dong), co va khong co vong dong kin
Gpi = Kp_v + Ki_v/s;
Gv  = Kv_s/s;
Ti  = feedback(Gpr*pade(Gdt, 4), 1);              % vong dong kin (xap xi Pade cho tre)
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1000 760]);
opt.XLim = [0.1 1e3];
[gmv, pmv, wgv, wcv] = margin(minreal(Gpi*Ti*Gv));
fc_v = wcv/2/pi; f180 = wgv/2/pi; GMdb = 20*log10(gmv);
fmax = 10^ceil(log10(f180*2));                     % mo rong truc tan so qua diem pha -180 do
bode_draw(f, {Gpi*Ti*Gv}, 2*pi*logspace(-1, log10(fmax), 3000), {'G_{PI}T_iK_v/s (có vòng dòng, trễ 1,5T_s)'}, ...
  sprintf('Vòng điện áp (tải nguồn dòng): K_p = %.3f, K_i = %.2f; f_c = %.1f Hz, PM = %.1f°, GM = %.1f dB', Kp_v, Ki_v, fc_v, pmv, GMdb), red);
annotate_margins(f, fc_v, pmv, f180, GMdb);
fprintf('Vong ap: f_180 = %.1f Hz, GM = %.1f dB\n', f180, GMdb);
drawnow; exportgraphics(f, fullfile(fig, 'fig_voltage_loop_bode.png'), 'Resolution', 150); close(f);

% 3) Vong dong so: PR Tustin G_PR(e^{jwTs}) . 1/(jwL + rL) . e^{-jw1,5Ts}  (nhu slide "Kiem tra on dinh cua ban so")
Gpr_z = tf(num_PR, den_PR, Ts);
wz = 2*pi*logspace(1, log10(fs/2) - 1e-4, 4000);
Lz = frd(squeeze(freqresp(Gpr_z, wz)).*squeeze(freqresp(Gdt, wz)), wz);
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1000 760]);
opt.XLim = [10 fs/2];
[gmz, pmz, wgz, wcz] = margin(Lz);
bode_draw(f, {Gpr*Gdt, Lz}, wz, {'PR liên tục, trễ 1,5T_s', 'PR Tustin, trễ 1,5T_s'}, ...
  sprintf('Vòng dòng số: f_c = %.0f Hz, PM = %.1f°, GM = %.1f dB', wcz/2/pi, pmz, 20*log10(gmz)));
annotate_margins(f, wcz/2/pi, pmz, wgz/2/pi, 20*log10(gmz));
drawnow; exportgraphics(f, fullfile(fig, 'fig5_current_loop_z.png'), 'Resolution', 150); close(f);
fprintf('Vong dong: fc = %.0f Hz, PM0 = %.1f, PM = %.1f, GM = %.1f dB\n', wc1/2/pi, pm0, pm1, 20*log10(gm1));
fprintf('Vong ap: fc = %.2f Hz, PM = %.1f, GM = %.1f dB\n', wcv/2/pi, pmv, 20*log10(gmv));
fprintf('Vong dong so: fc = %.0f Hz, PM = %.1f, GM = %.1f dB\n', wcz/2/pi, pmz, 20*log10(gmz));
