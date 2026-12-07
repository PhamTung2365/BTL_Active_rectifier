function [M, S] = run_case(mdl, o, fid, prefix)
%% CHAY MOT KICH BAN MO PHONG VA TINH CHI TIEU (goi tu run_v7.m)
%  o: name, label, h = [h3 h5 h7], sw_notch, sw_ff, plot; tuy chon: fn_v, xi_v, U_grid, q_adc (Phan 5)
run('params_sim.m');
name = o.name; label = o.label; h = o.h;
h3 = h(1); h5 = h(2); h7 = h(3); %#ok<NASGU>
sw_notch = o.sw_notch; sw_ff = o.sw_ff; %#ok<NASGU>
% PI ap gan cuc (bai giang): Kp = 2 xi wn / Kv_s, Ki = wn^2 / Kv_s
if isfield(o, 'xi_v'), xi_v = o.xi_v; end
if isfield(o, 'fn_v'), fn_v = o.fn_v; end
Kp_v = 2*xi_v*(2*pi*fn_v)/Kv_s;  Ki_v = (2*pi*fn_v)^2/Kv_s;
if isfield(o, 'U_grid'), U_grid = o.U_grid; end %#ok<NASGU>   % kich ban dien ap luoi +-10 %
if isfield(o, 'q_adc'), q_adc = o.q_adc; end %#ok<NASGU>
% kich ban nghich luu: o.t_rev, o.I_rev, o.t_end
if isfield(o, 't_rev'), t_rev = o.t_rev; I_rev = o.I_rev; t_end = o.t_end; end %#ok<NASGU>
dsp_par;                                   % he so DSP theo cac gia tri vua doi
tic;
out = sim(mdl, 'StopTime', 't_end', 'SrcWorkspace', 'current');
tsim = toc;
d = out.simlog;
S.t = d(:,1); S.e = d(:,2); S.is = d(:,3); S.ir = d(:,4); S.vdc = d(:,5); S.vr = d(:,6);
S.Im = d(:,7); S.m = d(:,8); S.th = d(:,9); S.f = d(:,10); S.vf = d(:,11); S.us = d(:,12);
T1 = 1/f_n;
I_rated = 2*P/Vm;

% --- Chi tieu xac lap (5 chu ky cuoi truoc moi buoc tai) ---
W.half = [t_up - 5*T1, t_up];          % 50% tai
W.full = [t_down - 5*T1, t_down];      % 100% tai
if t_rev < t_end, W.rev = [t_end - 5*T1, t_end]; end   % nghich luu (I_rev)
M = struct('name', name, 'label', label, 'tsim', tsim, 'Kp_v', Kp_v, 'Ki_v', Ki_v, 'xi_v', xi_v, 'fn_v', fn_v, 'sw_notch', sw_notch, 'sw_ff', sw_ff);
for wn = fieldnames(W)'
    w = W.(wn{1});
    k = S.t >= w(1) & S.t < w(2);
    [thd_i, Hi, I1, ph_i] = harm(S.is(k), Ts_log, f_n);
    [thd_e, He, E1, ph_e] = harm(S.e(k), Ts_log, f_n);
    P = mean(S.e(k).*S.is(k));
    q.THDi = thd_i; q.Hi = Hi; q.I1 = I1; q.THDe = thd_e; q.He = He;
    % IEEE 1547 tinh theo % dong dinh muc (TDD): I_R = 2P/Vm = 12,86 A
    q.Hd = Hi*I1/I_rated; q.TDD = thd_i*I1/I_rated;
    q.PF = P/(rms(S.e(k))*rms(S.is(k)));
    q.phi = wrapTo180((ph_i - ph_e)*180/pi);   % goc lech pha co ban i so voi e (do)
    q.Vdc = mean(S.vdc(k)); q.Vpp = max(S.vdc(k)) - min(S.vdc(k));
    q.P = P; q.track = max(abs(S.is(k) - S.ir(k)));
    M.(wn{1}) = q;
end
% --- Khoi dong ---
k = S.t >= t_en & S.t < t_en + 0.05;
M.start_imax = max(abs(S.is(k)));  M.start_err = max(abs(S.is(k) - S.ir(k)));
k = S.t < t_en;  M.pre_vdc = mean(S.vdc(S.t > t_en - 2*T1 & S.t < t_en));
M.pll_f = S.f(find(S.t <= t_en, 1, 'last'));
% --- Nhay tai: loc trung binh truot 10 ms de bo gon 100 Hz ---
nw = round(0.01/Ts_log);
vf = movmean(S.vdc, nw);
k = S.t >= t_up & S.t < t_down;  [M.sag, i1] = min(vf(k) - Vdc);  tk = S.t(k);
M.t_sag = tk(i1) - t_up;
M.rec_up = settle(S.t(k), vf(k), Vdc, 0.01*Vdc) - t_up;
k = S.t >= t_down & S.t < t_rev;  M.over = max(vf(k) - Vdc);
M.rec_down = settle(S.t(k), vf(k), Vdc, 0.01*Vdc) - t_down;
if t_rev < t_end
    k = S.t >= t_rev;  [M.rev_over, i1] = max(vf(k) - Vdc);  tk = S.t(k);
    M.t_rev_over = tk(i1) - t_rev;
    M.rec_rev = settle(S.t(k), vf(k), Vdc, 0.01*Vdc) - t_rev;
    M.rev_imax = max(abs(S.is(k)));
    M.rev_Im_min = min(S.Im(k));
end

% --- Ghi ket qua ---
p = @(varargin) fprintf(fid, varargin{:});
p('\n=== %s  (%s) ===\n', label, name);
p('Notch = %d, FF e_n = %d, Kp_v = %.4f A/V, Ki_v = %.3f (xi = %.3f, fn = %.1f Hz), h3/h5/h7 = %.0f/%.0f/%.0f %%, thoi gian mo phong %.1f s\n', ...
  sw_notch, sw_ff, Kp_v, Ki_v, xi_v, fn_v,100*h(1), 100*h(2), 100*h(3), tsim);
if strcmp(mdl, 'AR_digital')
    p('DSP: moi khau Tustin, ADC %s\n', ternary(q_adc >= 1, '12 bit', 'khong luong tu'));
end
p('Truoc t_en (cau diode): v_dc = %.1f V, PLL f = %.3f Hz\n', M.pre_vdc, M.pll_f);
p('Khoi dong: |i_s|max = %.2f A, |i_s - i_s*|max = %.2f A (50 ms dau)\n', M.start_imax, M.start_err);
for wn = fieldnames(W)'
    q = M.(wn{1});
    p('[%s tai] Vdc = %.2f V, gon pp = %.2f V, I1 = %.2f A, P = %.0f W, PF = %.4f, lech pha = %.2f deg\n', ...
      strrep(strrep(strrep(wn{1}, 'half', '50%'), 'full', '100%'), 'rev', 'nghich luu'), q.Vdc, q.Vpp, q.I1, q.P, q.PF, q.phi);
    p('          THD_i = %.2f %%, H3/H5/H7/H9 = %.2f/%.2f/%.2f/%.2f %% (so voi I1), |i-i*|max = %.2f A\n', ...
      q.THDi, q.Hi(3), q.Hi(5), q.Hi(7), q.Hi(9), q.track);
    p('          TDD = %.2f %%, H3/H5/H7/H9 = %.2f/%.2f/%.2f/%.2f %%, max H(11..17) = %.2f %% (so voi I dinh muc)\n', ...
      q.TDD, q.Hd(3), q.Hd(5), q.Hd(7), q.Hd(9), max(q.Hd(11:2:17)));
    p('          THD_e = %.2f %% (luoi)\n', q.THDe);
end
p('Nhay tai 50->100%%: sut %.1f V sau %.0f ms, ve +/-1%% sau %.0f ms\n', -M.sag, 1e3*M.t_sag, 1e3*M.rec_up);
p('Nhay tai 100->50%%: vot %.1f V, ve +/-1%% sau %.0f ms\n', M.over, 1e3*M.rec_down);
if t_rev < t_end
    p('Nghich luu (i_t: %.1f -> %.1f A tai %.2f s): vot %.1f V sau %.0f ms, ve +/-1%% sau %.0f ms, |i_s|max = %.2f A, I_m* min = %.2f A\n', ...
      I_load/2, I_rev, t_rev, M.rev_over, 1e3*M.t_rev_over, 1e3*M.rec_rev, M.rev_imax, M.rev_Im_min);
end
for wn = {'half', 'full'}
    q = M.(wn{1});
    ok = q.TDD < 5 && all(q.Hd(3:2:9) < 4) && all(q.Hd(11:2:15) < 2) && all(q.Hd(17:2:21) < 1.5) ...
         && all(q.Hd(23:2:33) < 0.6) && all(q.Hd(35:2:49) < 0.3);
    M.(wn{1}).ieee = ok;
    p('Dat IEEE 1547 (%s tai): %s\n', strrep(strrep(wn{1}, 'half', '50%'), 'full', '100%'), string(ok));
end

if o.plot, scope_plots([prefix name], label, S, M, W, t_en, t_up, t_down, Vdc); end
S.W = W;
end

function [thd, H, A1, ph1] = harm(x, Ts, f1)
% FFT tren so nguyen chu ky; H(h) = % so voi co ban, h = 1..50
N = numel(x);  X = fft(x(:))/N*2;  df = 1/(N*Ts);
idx = @(h) round(h*f1/df) + 1;
H = zeros(1, 50);
for hh = 1:50, H(hh) = abs(X(idx(hh))); end
A1 = H(1);  ph1 = angle(X(idx(1)));
H = 100*H/A1;
thd = sqrt(sum(H(2:50).^2));
end

function ts = settle(t, y, yref, tol)
% thoi diem cuoi cung y nam ngoai dai yref +/- tol
k = find(abs(y - yref) > tol, 1, 'last');
if isempty(k), ts = t(1); elseif k == numel(t), ts = NaN; else, ts = t(k + 1); end
end

function make_plots(name, label, S, M, W, t_en, t_up, t_down, Vdc)
c1 = [0.00 0.35 0.65]; c2 = [0.80 0.25 0.10]; c3 = [0.30 0.30 0.30];
set(0, 'DefaultAxesFontName', 'Arial', 'DefaultAxesFontSize', 10, 'DefaultLineLineWidth', 1);
% 1) Toan canh
f = figure('Visible', 'off', 'Position', [0 0 1100 780]);
tl = tiledlayout(f, 3, 1, 'TileSpacing', 'compact');
title(tl, ['Toàn cảnh – ' label], 'FontWeight', 'bold');
ax = nexttile; plot(S.t, S.vdc, 'Color', c1); hold on; plot(S.t, S.vr, '--', 'Color', c2, 'LineWidth', 1.3);
ylabel('u_{dc} (V)'); legend('u_{dc}', 'u_{dc}^*', 'Location', 'southeast'); grid on; ylim([270 420]);
evt(ax, t_en, t_up, t_down);
ax = nexttile; plot(S.t, S.is, 'Color', c1); hold on; plot(S.t, S.e/20, 'Color', c2);
ylabel('i_s (A), e_n/20 (V)'); legend('i_s', 'e_n / 20', 'Location', 'southeast'); grid on; evt(ax, t_en, t_up, t_down);
ax = nexttile; yyaxis left; plot(S.t, S.Im, 'Color', c1); ylabel('I_m^* (A)'); ylim([0 20]); ax.YAxis(1).Color = c1;
yyaxis right; plot(S.t, S.f, 'Color', c2); ylabel('f_{PLL} (Hz)'); ylim([44 56]); ax.YAxis(2).Color = c2;
xlabel('t (s)'); grid on; evt(ax, t_en, t_up, t_down);
exportgraphics(f, fullfile('figures', [name '_overview.png']), 'Resolution', 200); close(f);

% 2) Xac lap 100% tai
w = W.full; k = S.t >= w(2) - 0.04 & S.t < w(2);
f = figure('Visible', 'off', 'Position', [0 0 1100 650]);
tl = tiledlayout(f, 2, 1, 'TileSpacing', 'compact');
title(tl, sprintf('Xác lập 100%% tải – %s (THD_i = %.2f%%, PF = %.4f)', label, M.full.THDi, M.full.PF), 'FontWeight', 'bold');
ax = nexttile; yyaxis left; plot(S.t(k), S.e(k), 'Color', c2); ylabel('e_n (V)'); ylim([-400 400]);
ax.YAxis(1).Color = c2; ax.YAxis(2).Color = c1;
yyaxis right; plot(S.t(k), S.is(k), 'Color', c1); hold on; plot(S.t(k), S.ir(k), '--', 'Color', c3);
ylabel('i_s, i_s^* (A)'); ylim([-16 16]); legend('e_n', 'i_s', 'i_s^*', 'Location', 'southeast'); grid on;
nexttile; plot(S.t(k), S.vdc(k), 'Color', c1); ylabel('u_{dc} (V)'); xlabel('t (s)'); grid on;
exportgraphics(f, fullfile('figures', [name '_steady.png']), 'Resolution', 200); close(f);

% 3) Pho song hai dong luoi so voi gioi han IEEE 1547
f = figure('Visible', 'off', 'Position', [0 0 1000 420]);
hh = 2:40;
bar(hh, [M.half.Hd(hh); M.full.Hd(hh)]', 'grouped'); hold on;
lim = 4*(hh < 11) + 2*(hh >= 11 & hh < 17) + 1.5*(hh >= 17 & hh < 23) + 0.6*(hh >= 23 & hh < 35) + 0.3*(hh >= 35);
stairs([hh - 0.5, 40.5], [lim, lim(end)], 'r', 'LineWidth', 1.5);
xlabel('Bậc sóng hài h'); ylabel('% so với dòng định mức 12,86 A'); grid on; xlim([1.5 40.5]);
legend(sprintf('50%% tải (TDD = %.2f%%)', M.half.TDD), sprintf('100%% tải (TDD = %.2f%%)', M.full.TDD), ...
       'Giới hạn IEEE 1547 (hài lẻ)', 'Location', 'northeast');
title(['Phổ sóng hài dòng lưới – ' label]);
exportgraphics(f, fullfile('figures', [name '_spectrum.png']), 'Resolution', 200); close(f);

% 4) Nhay tai
f = figure('Visible', 'off', 'Position', [0 0 1100 650]);
tl = tiledlayout(f, 2, 2, 'TileSpacing', 'compact');
title(tl, ['Đáp ứng khi nhảy tải – ' label], 'FontWeight', 'bold');
for j = 1:2
    t0 = [t_up t_down]; t0 = t0(j);
    k = S.t >= t0 - 0.05 & S.t < t0 + 0.25;
    nexttile(j); plot(S.t(k), S.vdc(k), 'Color', c1); hold on; yline(Vdc*[0.99 1.01], ':', 'Color', c3, 'HandleVisibility', 'off');
    ylabel('u_{dc} (V)'); grid on; xline(t0, '--k', 'HandleVisibility', 'off');
    title(sprintf('%s', ternary(j == 1, 'Tải 50% \rightarrow 100%', 'Tải 100% \rightarrow 50%')));
    nexttile(j + 2); plot(S.t(k), S.is(k), 'Color', c1); hold on; plot(S.t(k), S.Im(k), 'Color', c2, 'LineWidth', 1.4);
    ylabel('i_s, I_m^* (A)'); xlabel('t (s)'); grid on; xline(t0, '--k', 'HandleVisibility', 'off'); legend('i_s', 'I_m^*', 'Location', 'southwest');
end
exportgraphics(f, fullfile('figures', [name '_loadstep.png']), 'Resolution', 200); close(f);

% 5) Khoi dong
f = figure('Visible', 'off', 'Position', [0 0 1100 600]);
tl = tiledlayout(f, 2, 1, 'TileSpacing', 'compact');
title(tl, ['Khởi động (cho phép điều khiển tại t = 0,1 s) – ' label], 'FontWeight', 'bold');
k = S.t >= t_en - 0.04 & S.t < t_en + 0.1;
nexttile; plot(S.t(k), S.is(k), 'Color', c1); hold on; plot(S.t(k), S.ir(k), '--', 'Color', c3); plot(S.t(k), S.e(k)/20, 'Color', c2);
ylabel('A'); legend('i_s', 'i_s^*', 'e_n/20', 'Location', 'southwest'); grid on; xline(t_en, '--k', 'HandleVisibility', 'off');
nexttile; plot(S.t(k), S.vdc(k), 'Color', c1); hold on; plot(S.t(k), S.vr(k), '--', 'Color', c2);
ylabel('u_{dc} (V)'); xlabel('t (s)'); grid on; xline(t_en, '--k', 'HandleVisibility', 'off'); legend('u_{dc}', 'u_{dc}^*', 'Location', 'southeast');
exportgraphics(f, fullfile('figures', [name '_startup.png']), 'Resolution', 200); close(f);
end

function evt(ax, t_en, t_up, t_down)
xline(ax, [t_en t_up t_down], ':k', 'HandleVisibility', 'off');
end

function r = ternary(c, a, b)
if c, r = a; else, r = b; end
end
