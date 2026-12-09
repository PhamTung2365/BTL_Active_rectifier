%% KICH BAN DIEN AP LUOI BIEN DONG +-10% (ban v9, mo hinh lien tuc AR_cont.slx)
%  Tai giu 100% tu t = 0,2 s; chi dien ap luoi thay doi:
%  U = 220 V (100%) -> 242 V (110%) tai t_U1 = 0,5 s -> 198 V (90%) tai t_U2 = 0,9 s
%  Bo dieu khien giu nguyen (PR + khu hai, PI ap, SOGI-PLL)
%  Ket qua: results_volt_v9.txt, figures/sim9c_volt_overview.png, figures/sim9c_volt_zoom.png
%  Chay: matlab -batch "cd simulation; run_volt"
function run_volt()
% (ham, khong phai script: PreLoadFcn cua mo hinh chay lai params_sim.m trong base workspace)
here = fileparts(mfilename('fullpath'));
cd(here);
build_model('cont');
run('params_sim.m');
fn_v = 4.5;
Kp_v = 2*xi_v*(2*pi*fn_v)/Kv_s;  Ki_v = (2*pi*fn_v)^2/Kv_s;
h3 = 0; h5 = 0; h7 = 0; sw_notch = 0; sw_ff = 0;
t_up = 0.20; t_down = 99; t_end = 1.30;            % 100% tai suot qua trinh doi dien ap
t_U1 = 0.50; dU1 = +0.10;                           % 220 -> 242 V
t_U2 = 0.90; dU2 = -0.20;                           % 242 -> 198 V
dsp_par;
tic; out = sim('AR_cont', 'StopTime', 't_end', 'SrcWorkspace', 'current'); tsim = toc;
d = out.simlog;
S.t = d(:,1); S.e = d(:,2); S.is = d(:,3); S.ir = d(:,4); S.vdc = d(:,5); S.vr = d(:,6);
S.Im = d(:,7); S.m = d(:,8); S.th = d(:,9); S.f = d(:,10);
Ug = U_grid*(1 + dU1*(S.t > t_U1) + dU2*(S.t > t_U2));                              % tri hieu dung dat cua luoi
nU = round(0.02/Ts_log);
Urms = sqrt(movmean(S.e.^2, [nU - 1, 0])); Urms(S.t < 0.02) = NaN;            % tri hieu dung do (20 ms gan nhat, nhan qua)
I_rated = 2*P/Vm;
vf = movmean(S.vdc, round(0.01/Ts_log));

fid = fopen(fullfile(here, 'results_volt_v9.txt'), 'w', 'n', 'UTF-8');
p = @(varargin) fprintf(fid, varargin{:});
p('KICH BAN DIEN AP LUOI +-10%% (AR_cont, tai 100%% co dinh) - %s, mo phong %.1f s\n', datestr(now, 'yyyy-mm-dd HH:MM'), tsim);
p('Tai 100%% tu t = %.1f s; U: %.0f -> %.0f V tai %.1f s -> %.0f V tai %.1f s\n', t_up, U_grid, U_grid*(1 + dU1), t_U1, U_grid*(1 + dU1 + dU2), t_U2);
tw = [t_U1, t_U2, t_end];  Uw = U_grid*[1, 1 + dU1, 1 + dU1 + dU2];
for j = 1:3
    k = S.t >= tw(j) - 5/f_grid & S.t < tw(j);
    [Hd, I1] = harm_f(S.is(k), S.t(k), f_grid, I_rated);
    q.U = Uw(j); q.I1 = I1; q.TDD = sqrt(sum(Hd(2:50).^2)); q.Hd = Hd;
    q.PF = mean(S.e(k).*S.is(k))/(rms(S.e(k))*rms(S.is(k)));
    q.Vdc = mean(S.vdc(k)); q.Vpp = max(S.vdc(k)) - min(S.vdc(k));
    q.track = max(abs(S.is(k) - S.ir(k)));
    q.Im = mean(S.Im(k)); q.m = max(abs(S.m(k)));
    R(j) = q; %#ok<AGROW>
    p('[U = %.0f V, %.2f-%.2f s] Vdc = %.2f V, gon pp = %.2f V, I1 = %.2f A (I1rms = %.2f A), I_m* = %.2f A, |m|max = %.3f, PF = %.4f, TDD = %.2f %%, H3/H5/H7 = %.2f/%.2f/%.2f %%, |i-i*|max = %.2f A\n', ...
      q.U, tw(j) - 5/f_grid, tw(j), q.Vdc, q.Vpp, q.I1, q.I1/sqrt(2), q.Im, q.m, q.PF, q.TDD, Hd(3), Hd(5), Hd(7), q.track);
end
ts = [t_U1, t_U2];  te = [t_U2, t_end];
for j = 1:2
    k = S.t >= ts(j) & S.t < te(j) - 0.02;              % bo 20 ms cuoi (movmean bi lech o mep)
    tk = S.t(k); yk = vf(k) - Vdc;
    [dv, i1] = max(abs(yk));
    kk = find(abs(yk) > 0.01*Vdc, 1, 'last');
    if isempty(kk), trec = 0; elseif kk == numel(tk), trec = NaN; else, trec = tk(kk + 1) - ts(j); end
    T(j).dv = yk(i1); T(j).tdv = tk(i1) - ts(j); T(j).trec = trec; %#ok<AGROW>
    T(j).Immin = min(S.Im(k)); T(j).Immax = max(S.Im(k)); T(j).ismax = max(abs(S.is(k))); %#ok<AGROW>
    p('Buoc ap %.0f -> %.0f V: u_dc - 400 (loc 10 ms) cuc tri = %+.2f V sau %.0f ms; ve +/-1%% sau %.0f ms; |i_s|max = %.2f A; |i-i*|max = %.2f A; I_m* = %.2f..%.2f A\n', ...
      Uw(j), Uw(j + 1), T(j).dv, 1e3*T(j).tdv, 1e3*trec, T(j).ismax, max(abs(S.is(k) - S.ir(k))), T(j).Immin, T(j).Immax);
end
fclose(fid);
save(fullfile(here, 'results_volt_v9.mat'), 'R', 'T', '-v7.3');

% ---- Hinh ----
C = scope_colors();
k = S.t >= 0.3;
[f, ax] = scope_fig(4, 1000);
scope_line(ax(1), S.t(k), [S.vdc(k) S.vr(k)], [C.blue; C.red], {'u_{dc}', 'u_{dc}^*'}, [2 1.5]);
title(ax(1), 'Điện áp một chiều (V)'); ylim(ax(1), [Vdc - 25, Vdc + 25]);
scope_line(ax(2), S.t(k), [S.e(k)/20 S.is(k)], [C.red; C.blue], {'e_n/20', 'i_s'}, [1 1.5]);
title(ax(2), 'Dòng điện lưới (A) và điện áp lưới/20 (V)'); ylim(ax(2), [-25 25]);
scope_line(ax(3), S.t(k), S.Im(k), C.green, {}, 2);
title(ax(3), 'Biên độ dòng đặt I_m^* (A)'); ylim(ax(3), [10 18]);
scope_line(ax(4), S.t(k), [Ug(k) Urms(k)], [C.gray; C.purple], {'U đặt', 'U đo (rms 20 ms)'}, [1.5 2]);
title(ax(4), 'Điện áp hiệu dụng lưới (V)'); ylim(ax(4), [180 260]);
for a = ax', xline(a, [t_U1 t_U2], '--k', 'HandleVisibility', 'off'); end
scope_save(f, ax, 'sim9c_volt_overview.png');

% Zoom quanh hai buoc dien ap
[f, ax] = scope_fig(2, 620);
linkaxes(ax, 'off');
for j = 1:2
    k = S.t >= ts(j) - 0.04 & S.t < ts(j) + 0.08;
    scope_line(ax(j), S.t(k), [S.e(k)/20 S.is(k) S.ir(k)], [C.red; C.blue; C.gray], {'e_n/20', 'i_s', 'i_s^*'}, [1.5 2 1.2]);
    xline(ax(j), ts(j), '--k', 'HandleVisibility', 'off'); ylim(ax(j), [-22 22]);
    title(ax(j), sprintf('U lưới %.0f \\rightarrow %.0f V tại t = %.1f s: e_n/20 (V), i_s, i_s^* (A)', Uw(j), Uw(j + 1), ts(j)));
end
for a = ax', xlabel(a, 'Time', 'FontSize', 15); end
exportgraphics(f, fullfile('figures', 'sim9c_volt_zoom.png'), 'Resolution', 150); close(f);
type(fullfile(here, 'results_volt_v9.txt'));
end

function [Hd, I1] = harm_f(x, t, f1, I_rated)
% Bien do song hai bac h = 1..50 tai h*f1 (chieu len co so phuc tren so nguyen chu ky), % dong dinh muc
H = zeros(1, 50);
for h = 1:50, H(h) = abs(2*mean(x(:).*exp(-1j*2*pi*h*f1*t(:)))); end
I1 = H(1); Hd = 100*H/I_rated;
end
