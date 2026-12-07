%% BODE VONG DONG / VONG AP VOI MACH LOC LCL VA BO KHU HAI (ban v9) - cho slide 11, 12
%  Vong dong: thiet ke theo mo hinh loc L (PR, f_c = 500 Hz); kiem tra voi doi tuong LCL day du + khu hai 3, 5, 7 + tre 1,5Ts
%  Chay: matlab -batch "cd design; bode_lcl"
here = fileparts(mfilename('fullpath'));
run(fullfile(here, '..', 'simulation', 'params_sim.m'));
fig = fullfile(here, 'figures');
s = tf('s');
Gpr  = tf(num_PRc, den_PRc);                                   % PR khong ly tuong (wrc = pi)
Ghc  = 0;
for j = 1:numel(H_hc)
    Ghc = Ghc + tf([2*K_hc(j)*wrc 0], [1 2*wrc (H_hc(j)*w0)^2]);   % khu hai: K_ir/k
end
GL   = 1/(L*s + rL);                                           % mo hinh loc L (thiet ke)
Zc   = Rd + 1/(Cf*s);
Glcl = minreal(Zc/((Li*s + rLi)*(Lg*s + rLg) + Zc*((Li*s + rLi) + (Lg*s + rLg))));   % u_s -> i_s
w = 2*pi*logspace(1, log10(fs/2), 4000);
dl = exp(-1j*w*Td);
frdL   = frd(squeeze(freqresp(Gpr*GL, w)).*dl(:), w);
frdLCL = frd(squeeze(freqresp((Gpr + Ghc)*Glcl, w)).*dl(:), w);
[gm0, pm0, wg0, wc0] = margin(frdL);
[gm1, pm1, wg1, wc1] = margin(frdLCL);
fprintf('Vong dong, mo hinh L, PR:         fc = %.0f Hz, PM = %.1f deg, GM = %.1f dB (f = %.0f Hz)\n', wc0/2/pi, pm0, 20*log10(gm0), wg0/2/pi);
fprintf('Vong dong, LCL, PR + khu hai:     fc = %.0f Hz, PM = %.1f deg, GM = %.1f dB (f = %.0f Hz)\n', wc1/2/pi, pm1, 20*log10(gm1), wg1/2/pi);
% Bien do tai cac tan so hai (kiem tra dinh khu hai)
for h = [1 3 5 7]
    fprintf('   |L(j%d w0)| = %.1f dB\n', h, 20*log10(abs(evalfr((Gpr + Ghc)*Glcl, 1j*h*w0))));
end

blue = [0 0.447 0.741]; red = [0.85 0.325 0.098];
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1000 760]);
bode_draw(f, {frdL, frdLCL}, w, {'Thiết kế: PR · lọc L · trễ 1,5T_s', 'Kiểm tra: (PR + khử hài) · LCL · trễ 1,5T_s'}, ...
  sprintf('Vòng dòng điện: f_c = %.0f Hz; PM = %.1f°; GM = %.1f dB (LCL + khử hài)', wc1/2/pi, pm1, 20*log10(gm1)), [blue; red]);
annotate_margins(f, wc1/2/pi, pm1, wg1/2/pi, 20*log10(gm1));
drawnow; exportgraphics(f, fullfile(fig, 'fig_current_loop_bode_lcl.png'), 'Resolution', 150); close(f);

% Vong ap: PI . T_i . K_v/s, T_i = vong dong kin (LCL + khu hai, Pade cho tre)
Gpi = Kp_v + Ki_v/s;
Gv  = Kv_s/s;
Ti  = feedback((Gpr + Ghc)*Glcl*pade(exp(-Td*s), 4), 1);
wv = 2*pi*logspace(-1, 4, 4000);
frdV = frd(squeeze(freqresp(Gpi*Ti*Gv, wv)), wv);
[gmv, pmv, wgv, wcv] = margin(frdV);
fprintf('Vong ap: Kp = %.3f, Ki = %.2f, fc = %.2f Hz, PM = %.1f deg, GM = %.1f dB (f = %.0f Hz)\n', Kp_v, Ki_v, wcv/2/pi, pmv, 20*log10(gmv), wgv/2/pi);
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1000 760]);
bode_draw(f, {frdV}, wv, {'G_{PI}T_iK_v/s (vòng dòng LCL + khử hài, trễ 1,5T_s)'}, ...
  sprintf('Vòng điện áp: K_p = %.3f, K_i = %.2f; f_c = %.1f Hz, PM = %.1f°, GM = %.1f dB', Kp_v, Ki_v, wcv/2/pi, pmv, 20*log10(gmv)), red);
annotate_margins(f, wcv/2/pi, pmv, wgv/2/pi, 20*log10(gmv));
drawnow; exportgraphics(f, fullfile(fig, 'fig_voltage_loop_bode_lcl.png'), 'Resolution', 150); close(f);
