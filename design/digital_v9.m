%% THIET KE SO BAN v9 (Phan 5): he so Tustin, chuan hoa, on dinh vong so (LCL + khu hai, da toc do T_s / T_v)
%  Chay: matlab -batch "cd design; digital_v9"   ->  figures/fig5_current_loop_z.png, digital_v9_output.txt
here = fileparts(mfilename('fullpath'));
run(fullfile(here, '..', 'simulation', 'params_sim.m'));
fig = fullfile(here, 'figures');
fid = fopen(fullfile(here, 'digital_v9_output.txt'), 'w', 'n', 'UTF-8'); out = @(varargin) fprintf(fid, varargin{:});
s = tf('s'); z = tf('z', Ts);
% ---- PI ap (T_v = 1 ms) ----
b0 = Kp_v + Ki_v*Tv/2; b1 = -(Kp_v - Ki_v*Tv/2);
out('PI ap: Kp = %.6f, Ki = %.4f, Tv = %g s: G_PI(z) = (%.6f %+.6f z^-1)/(1 - z^-1)\n', Kp_v, Ki_v, Tv, b0, b1);
out('   heso_P = Kp*Udc_b/I_b = %.4f, heso_I = Ki*Tv*Udc_b/I_b = %.5f, gioi han I_m* = +-%g A = +-%.2f pu\n', Kp_v*Udc_b/I_b, Ki_v*Tv*Udc_b/I_b, Im_max, Im_max/I_b);
% ---- PR + khu hai (T_s = 50 us) ----
out('PR ly tuong: Kp_i = %.4f, Kr = %.2f, wrc = %g; Tustin co prewarp tai tan so cong huong\n', Kp_i, Kr_i, wrc);
Kw = w0/tan(w0*Ts/2); a0 = Kw^2 + w0^2;              % s = Kw (z-1)/(z+1), Kw = w0/tan(w0 Ts/2)
out('   biquad cong huong: b0 = Kr Kw/a0 = %.6e, b1 = 0, b2 = -b0, a1 = -2cos(w0 Ts) = %.6f, a2 = %.6f\n', Kr_i*Kw/a0, den_PR(2), den_PR(3));
out('   PR ca khau Kp (num_PR) = [%.6f %.6f %.6f], den = [1 %.6f %.6f]\n', num_PR, den_PR(2:3));
out('   chuan hoa b*I_b/U_b = [%.6f %.6f %.6f]\n', num_PR*I_b/U_b);
out('   |cuc| PR = %.9f (tren vong tron don vi), goc = %.4f Hz\n', max(abs(roots(den_PR))), angle(roots(den_PR(1:3)))'*[1;0]/(2*pi*Ts));
for j = 1:3
    k = H_hc(j);
    out('   khu hai k = %d: Kr/k = %.1f, b0 = %.6e, a1 = %.6f, a2 = %.6f; chuan hoa b0 = %.6e\n', k, Kr_hc(j), num_HC(j,1), den_HC(j,2), den_HC(j,3), num_HC(j,1)*I_b/U_b);
    wd = 2/Ts*atan(k*w0*Ts/2);
    out('      Tustin khong prewarp: dinh %.0f Hz -> %.3f Hz; co prewarp: dinh tai %.3f Hz\n', k*50, wd/2/pi, abs(angle(roots(den_HC(j,:))))'*[1;0]/(2*pi*Ts));
end
Cz = tf(num_PR, den_PR, Ts); for j = 1:3, Cz = Cz + tf(num_HC(j,:), den_HC(j,:), Ts); end
Cc = tf(num_PRc, den_PRc); for j = 1:3, Cc = Cc + tf([Kr_hc(j) 0], [1 2*wrc (H_hc(j)*w0)^2]); end
% ---- On dinh vong dong so: C(z) . z^-1 . ZOH{LCL} ----
Zc = Rd + 1/(Cf*s);
Glcl = minreal(Zc/((Li*s + rLi)*(Lg*s + rLg) + Zc*((Li*s + rLi) + (Lg*s + rLg))));
Gz = c2d(Glcl, Ts, 'zoh');
wz = 2*pi*logspace(1, log10(fs/2) - 1e-3, 5000);
fr = @(G, w) squeeze(freqresp(G, w));   % dap ung tung khau roi nhan (tranh sai so so khi nhan tf co cuc tren truc ao / vong tron don vi)
Lc = frd(fr(Cc, wz).*fr(Glcl, wz).*exp(-1j*wz(:)*Td), wz);
Lz = frd(fr(Cz, wz).*fr(Gz, wz).*exp(-1j*wz(:)*Ts), wz);
[gm0, pm0, wg0, wc0] = margin(Lc); [gm1, pm1, wg1, wc1] = margin(Lz);
out('Vong dong lien tuc (LCL + khu hai, tre 1,5Ts): fc = %.0f Hz, PM = %.1f, GM = %.1f dB @ %.0f Hz\n', wc0/2/pi, pm0, 20*log10(gm0), wg0/2/pi);
out('Vong dong so (Tustin, z^-1, ZOH LCL):         fc = %.0f Hz, PM = %.1f, GM = %.1f dB @ %.0f Hz\n', wc1/2/pi, pm1, 20*log10(gm1), wg1/2/pi);
out('   cuc vong kin so: max|p| = %.5f\n', max(abs(pole(feedback(Cz*Gz/z, 1)))));
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 700 680]);
bode_draw(f, {Lc, Lz}, wz, {'Liên tục: (PR + khử hài)·LCL·e^{-1,5sT_s}', 'Số: Tustin · z^{-1} · ZOH\{LCL\}'}, ...
  sprintf('Vòng dòng số: f_c = %.0f Hz, PM = %.1f°, GM = %.1f dB', wc1/2/pi, pm1, 20*log10(gm1)), [], 17);
annotate_margins(f, wc1/2/pi, pm1, wg1/2/pi, 20*log10(gm1), 15);
drawnow; exportgraphics(f, fullfile(fig, 'fig5_current_loop_z.png'), 'Resolution', 150); close(f);
% ---- Vong ap so (T_v = 1 ms): PI Tustin . ZOH_Tv{T_i . Kv/s} ----
Ti = minreal(feedback(Cc*Glcl*pade(exp(-Td*s), 4), 1));
Gpv = c2d(ss(Ti*Kv_s/s), Tv, 'zoh');
Cv = tf([b0 b1], [1 -1], Tv);
wv = 2*pi*logspace(-1, log10(0.5/Tv) - 1e-3, 3000);
Lv = frd(squeeze(freqresp(Cv*Gpv, wv)), wv);
Lvc = frd(squeeze(freqresp((Kp_v + Ki_v/s)*Ti*Kv_s/s, wv)), wv);
[gmv, pmv, wgv, wcv] = margin(Lv); [gmc, pmc, ~, wcc] = margin(Lvc);
out('Vong ap lien tuc: fc = %.2f Hz, PM = %.1f; so (Tv = 1 ms): fc = %.2f Hz, PM = %.1f, GM = %.1f dB @ %.0f Hz\n', wcc/2/pi, pmc, wcv/2/pi, pmv, 20*log10(gmv), wgv/2/pi);
% ---- PLL (khong doi): ----
out('PLL: Kp = %.1f, Ki = %.0f, heso = %.4f; %.4e\n', Kp_pll, Ki_pll, Kp_pll/(2*pi*F_b), Ki_pll*Ts/(2*pi*F_b));
fclose(fid); type(fullfile(here, 'digital_v9_output.txt'));
