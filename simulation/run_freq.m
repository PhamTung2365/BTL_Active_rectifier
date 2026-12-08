%% KICH BAN TAN SO LUOI BIEN DONG +-1% (ban v9, mo hinh lien tuc AR_cont.slx)
%  Tai 100% tu t = 0,2 s; tan so luoi nhay 50 -> 50,5 Hz tai t_f1 = 0,5 s, 50,5 -> 49,5 Hz tai t_f2 = 0,9 s (pha lien tuc)
%  Bo dieu khien giu nguyen: PR + khu hai dat tai 50 Hz (w_rc = pi rad/s, tuc +-1%), SOGI-PLL bam tan so
%  Ket qua: results_freq_v9.txt, figures/sim9c_freq_overview.png, figures/sim9c_freq_zoom.png
%  Chay: matlab -batch "cd simulation; run_freq"
function run_freq()
% (ham, khong phai script: PreLoadFcn cua mo hinh chay lai params_sim.m trong base workspace)
here = fileparts(mfilename('fullpath'));
cd(here);
build_model('cont');
run('params_sim.m');
fn_v = 4.5;
Kp_v = 2*xi_v*(2*pi*fn_v)/Kv_s;  Ki_v = (2*pi*fn_v)^2/Kv_s;
h3 = 0; h5 = 0; h7 = 0; sw_notch = 0; sw_ff = 0;
t_up = 0.20; t_down = 99; t_end = 1.30;            % 100% tai suot qua trinh doi tan so
t_f1 = 0.50; df1 = +0.5;                            % 50 -> 50,5 Hz
t_f2 = 0.90; df2 = -1.0;                            % 50,5 -> 49,5 Hz
dsp_par;
tic; out = sim('AR_cont', 'StopTime', 't_end', 'SrcWorkspace', 'current'); tsim = toc;
d = out.simlog;
S.t = d(:,1); S.e = d(:,2); S.is = d(:,3); S.ir = d(:,4); S.vdc = d(:,5); S.vr = d(:,6);
S.Im = d(:,7); S.m = d(:,8); S.th = d(:,9); S.f = d(:,10);
fg = f_grid + df1*(S.t > t_f1) + df2*(S.t > t_f2);                                   % tan so luoi that
thg = 2*pi*(f_grid*S.t + df1*max(S.t - t_f1, 0) + df2*max(S.t - t_f2, 0));          % pha luoi that
I_rated = 2*P/Vm;
vf = movmean(S.vdc, round(0.01/Ts_log));

fid = fopen(fullfile(here, 'results_freq_v9.txt'), 'w', 'n', 'UTF-8');
p = @(varargin) fprintf(fid, varargin{:});
p('KICH BAN TAN SO LUOI +-1%% (AR_cont, PR + khu hai dat tai 50 Hz, w_rc = pi) - %s, mo phong %.1f s\n', datestr(now, 'yyyy-mm-dd HH:MM'), tsim);
p('Tai 100%% tu t = %.1f s; f: 50 -> %.1f Hz tai %.1f s -> %.1f Hz tai %.1f s\n', t_up, f_grid + df1, t_f1, f_grid + df1 + df2, t_f2);
tw = [t_f1, t_f2, t_end];  fw = [f_grid, f_grid + df1, f_grid + df1 + df2];
for j = 1:3
    k = S.t >= tw(j) - 5/fw(j) & S.t < tw(j);
    [Hd, I1] = harm_f(S.is(k), S.t(k), fw(j), I_rated);
    q.f = fw(j); q.I1 = I1; q.TDD = sqrt(sum(Hd(2:50).^2)); q.Hd = Hd;
    q.PF = mean(S.e(k).*S.is(k))/(rms(S.e(k))*rms(S.is(k)));
    q.Vdc = mean(S.vdc(k)); q.Vpp = max(S.vdc(k)) - min(S.vdc(k));
    q.track = max(abs(S.is(k) - S.ir(k)));
    q.fpll = mean(S.f(k));
    q.fpp = max(S.f(k)) - min(S.f(k));
    q.dth = max(abs(rad2deg(angle(exp(1j*(S.th(k) - thg(k)))))));               % sai lech pha PLL (do)
    R(j) = q; %#ok<SAGROW>
    p('[f = %.1f Hz, %.2f-%.2f s] Vdc = %.2f V, gon pp = %.2f V, I1 = %.2f A, PF = %.4f, TDD = %.2f %%, H3/H5/H7 = %.2f/%.2f/%.2f %%, |i-i*|max = %.2f A, f_PLL = %.3f Hz (gon pp %.2f Hz), |th_PLL - th|max = %.2f do\n', ...
      q.f, tw(j) - 5/fw(j), tw(j), q.Vdc, q.Vpp, q.I1, q.PF, q.TDD, Hd(3), Hd(5), Hd(7), q.track, q.fpll, q.fpp, q.dth);
end
ts = [t_f1, t_f2];  te = [t_f2, t_end];
for j = 1:2
    k = S.t >= ts(j) & S.t < te(j) - 0.02;              % bo 20 ms cuoi (movmean bi lech o mep)
    [dv, i1] = max(abs(vf(k) - Vdc)); tk = S.t(k);
    fn = fw(j + 1);
    ff = movmean(S.f, round(0.01/Ts_log)); ff = ff(k);
    kk = find(abs(ff - fn) > 0.05, 1, 'last'); if isempty(kk), kk = 0; end; kk = min(kk, numel(tk) - 1);   % PLL (loc 10 ms) vao +-0,05 Hz
    [dth, i2] = max(abs(rad2deg(angle(exp(1j*(S.th(k) - thg(k)))))));
    p('Buoc tan so %.1f -> %.1f Hz: |u_dc - 400|max (loc 10 ms) = %.2f V sau %.0f ms; PLL vao +-0,05 Hz sau %.0f ms; |th_PLL - th|max = %.2f do sau %.0f ms; |i-i*|max = %.2f A; I_m* = %.2f..%.2f A\n', ...
      fw(j), fn, dv, 1e3*(tk(i1) - ts(j)), 1e3*(tk(kk + 1) - ts(j)), dth, 1e3*(tk(i2) - ts(j)), ...
      max(abs(S.is(k) - S.ir(k))), min(S.Im(k)), max(S.Im(k)));
end
fclose(fid);
save(fullfile(here, 'results_freq_v9.mat'), 'R', '-v7.3');

% ---- Hinh ----
C = scope_colors();
k = S.t >= 0.3;
[f, ax] = scope_fig(4, 1000);
scope_line(ax(1), S.t(k), [S.vdc(k) S.vr(k)], [C.blue; C.red], {'u_{dc}', 'u_{dc}^*'}, [2 1.5]);
title(ax(1), 'Điện áp một chiều (V)'); ylim(ax(1), [Vdc - 15, Vdc + 15]);
scope_line(ax(2), S.t(k), [S.e(k)/20 S.is(k)], [C.red; C.blue], {'e_n/20', 'i_s'}, [1 1.5]);
title(ax(2), 'Dòng điện lưới (A) và điện áp lưới/20 (V)'); ylim(ax(2), [-25 25]);
scope_line(ax(3), S.t(k), S.Im(k), C.green, {}, 2);
title(ax(3), 'Biên độ dòng đặt I_m^* (A)'); ylim(ax(3), [10 16]);
scope_line(ax(4), S.t(k), [fg(k) S.f(k)], [C.gray; C.purple], {'f lưới', 'f_{PLL}'}, [1.5 2]);
title(ax(4), 'Tần số lưới và tần số ước lượng bởi PLL (Hz)'); ylim(ax(4), [49 51]);
for a = ax', xline(a, [t_f1 t_f2], '--k', 'HandleVisibility', 'off'); end
scope_save(f, ax, 'sim9c_freq_overview.png');

% Zoom quanh hai buoc tan so
[f, ax] = scope_fig(2, 620);
linkaxes(ax, 'off');
for j = 1:2
    k = S.t >= ts(j) - 0.04 & S.t < ts(j) + 0.08;
    scope_line(ax(j), S.t(k), [S.e(k)/20 S.is(k) S.ir(k)], [C.red; C.blue; C.gray], {'e_n/20', 'i_s', 'i_s^*'}, [1.5 2 1.2]);
    xline(ax(j), ts(j), '--k', 'HandleVisibility', 'off'); ylim(ax(j), [-22 22]);
    title(ax(j), sprintf('f lưới %.1f \\rightarrow %.1f Hz tại t = %.1f s: e_n/20 (V), i_s, i_s^* (A)', fw(j), fw(j + 1), ts(j)));
end
for a = ax', xlabel(a, 'Time', 'FontSize', 15); end
exportgraphics(f, fullfile('figures', 'sim9c_freq_zoom.png'), 'Resolution', 150); close(f);
type(fullfile(here, 'results_freq_v9.txt'));
end

function [Hd, I1] = harm_f(x, t, f1, I_rated)
% Bien do song hai bac h = 1..50 tai h*f1 (chieu len co so phuc tren so nguyen chu ky), % dong dinh muc
H = zeros(1, 50);
for h = 1:50, H(h) = abs(2*mean(x(:).*exp(-1j*2*pi*h*f1*t(:)))); end
I1 = H(1); Hd = 100*H/I_rated;
end
