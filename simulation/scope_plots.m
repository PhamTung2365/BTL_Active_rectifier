function scope_plots(name, label, S, M, W, t_en, t_up, t_down, Vdc) %#ok<INUSL>
%% VE KET QUA MOT KICH BAN THEO KIEU SIMULINK SCOPE (goi tu run_case.m)
%  Cac do thi xep chong, moi truc co tieu de rieng kem don vi, truc hoanh "Time".
%  Hinh luu vao figures/<name>_{overview,steady,loadstep,startup,spectrum}.png
C = scope_colors();
w = W.full;

% 1) Toan canh
[f, ax] = scope_fig(4, 1000);
k = true(size(S.t));
scope_line(ax(1), S.t(k), [S.vdc(k) S.vr(k)], [C.blue; C.red], {'u_{dc}', 'u_{dc}^*'}, [2 1.5]);
title(ax(1), 'Điện áp một chiều (V)'); ylim(ax(1), [250 450]);
scope_line(ax(2), S.t(k), [S.e(k)/20 S.is(k)], [C.red; C.blue], {'e_n/20', 'i_s'}, [1 1.5]);
title(ax(2), 'Dòng điện lưới (A) và điện áp lưới/20 (V)'); ylim(ax(2), [-25 25]);
scope_line(ax(3), S.t(k), S.Im(k), C.green, {}, 2);
title(ax(3), 'Biên độ dòng đặt I_m^* (A)'); ylim(ax(3), [0 20]);
scope_line(ax(4), S.t(k), S.f(k), C.purple, {}, 2);
title(ax(4), 'Tần số lưới ước lượng bởi PLL (Hz)'); ylim(ax(4), [48 52]);
scope_save(f, ax, [name '_overview.png']);

% 2) Xac lap 100% tai (4 chu ky cuoi truoc khi giam tai)
k = S.t >= w(2) - 0.08 & S.t < w(2);
[f, ax] = scope_fig(2, 620);
scope_line(ax(1), S.t(k), [S.e(k)/20 S.is(k) S.ir(k)], [C.red; C.blue; C.gray], {'e_n/20', 'i_s', 'i_s^*'}, [2 2 1.2]);
title(ax(1), 'Điện áp lưới/20 (V), dòng điện lưới và dòng đặt (A)'); ylim(ax(1), [-20 20]);
scope_line(ax(2), S.t(k), S.vdc(k), C.green, {}, 2);
title(ax(2), 'Điện áp một chiều (V)');
scope_save(f, ax, [name '_steady.png']);

% 3) Nhay tai 50% -> 100% -> 50%
k = S.t >= t_up - 0.1 & S.t < t_down + 0.3;
[f, ax] = scope_fig(2, 620);
scope_line(ax(1), S.t(k), S.vdc(k), C.blue, {}, 2);
plot(ax(1), S.t(k), Vdc*0.99 + 0*S.t(k), ':', 'Color', C.gray, 'LineWidth', 1);
plot(ax(1), S.t(k), Vdc*1.01 + 0*S.t(k), ':', 'Color', C.gray, 'LineWidth', 1);
title(ax(1), 'Điện áp một chiều (V)'); ylim(ax(1), [Vdc - 30, Vdc + 30]);
scope_line(ax(2), S.t(k), [S.is(k) S.Im(k)], [C.blue; C.red], {'i_s', 'I_m^*'}, [1.5 2]);
title(ax(2), 'Dòng điện lưới và biên độ dòng đặt (A)'); ylim(ax(2), [-20 20]);
scope_save(f, ax, [name '_loadstep.png']);

% 4) Khoi dong (cho phep dieu khien tai t_en)
k = S.t >= t_en - 0.04 & S.t < t_en + 0.16;
[f, ax] = scope_fig(2, 620);
scope_line(ax(1), S.t(k), [S.e(k)/20 S.is(k) S.ir(k)], [C.red; C.blue; C.gray], {'e_n/20', 'i_s', 'i_s^*'}, [1.5 2 1.2]);
title(ax(1), 'Điện áp lưới/20 (V), dòng điện lưới và dòng đặt (A)'); ylim(ax(1), [-25 25]);
scope_line(ax(2), S.t(k), [S.vdc(k) S.vr(k)], [C.blue; C.red], {'u_{dc}', 'u_{dc}^*'}, [2 1.5]);
title(ax(2), 'Điện áp một chiều (V)');
scope_save(f, ax, [name '_startup.png']);

% 5) Pho song hai dong luoi
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1200 420]);
ax = axes(f); hh = 2:40;
b = bar(ax, hh, [M.half.Hd(hh); M.full.Hd(hh)]', 'grouped'); hold(ax, 'on');
b(1).FaceColor = C.green; b(2).FaceColor = C.blue;
lim = 4*(hh < 11) + 2*(hh >= 11 & hh < 17) + 1.5*(hh >= 17 & hh < 23) + 0.6*(hh >= 23 & hh < 35) + 0.3*(hh >= 35);
stairs(ax, [hh - 0.5, 40.5], [lim, lim(end)], 'Color', C.red, 'LineWidth', 2);
scope_axes(ax); xlim(ax, [1.5 40.5]);
xlabel(ax, 'Bậc sóng hài', 'FontSize', 15); title(ax, 'Sóng hài dòng điện lưới (% dòng định mức)');
legend(ax, sprintf('50%% tải, TDD = %.2f%%', M.half.TDD), sprintf('100%% tải, TDD = %.2f%%', M.full.TDD), ...
       'Giới hạn IEEE 1547', 'Location', 'northeast', 'FontSize', 13);
exportgraphics(f, fullfile('figures', [name '_spectrum.png']), 'Resolution', 150); close(f);
end
