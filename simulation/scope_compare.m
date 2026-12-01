function scope_compare(prefix, S, R, pairI, pairH)
%% SO SANH BO DIEU KHIEN LIEN TUC VA SO (cung kich ban) THEO KIEU SIMULINK SCOPE
%  load results_v8.mat; scope_compare('sim5d_', S, R, {'c_ideal','d_ideal'}, {'c_harm','d_harm'})
run('params_sim.m');
C = scope_colors();
pairs = {pairI, pairH};
ttl = {'lưới 220 V', 'lưới có hài bậc 3, 5, 7'};

% 1) Dong luoi xac lap 100% tai
[f, ax] = scope_fig(2, 620);
for j = 1:2
    a = S.(pairs{j}{1}); b = S.(pairs{j}{2});
    k = a.t >= t_down - 0.06 & a.t < t_down;
    scope_line(ax(j), a.t(k), [a.e(k)/20 a.is(k) b.is(k)], [C.red; C.blue; C.green], ...
               {'e_n/20', 'i_s liên tục', 'i_s số'}, [1.5 2.5 1.5]);
    title(ax(j), ['Điện áp lưới/20 (V) và dòng điện lưới (A) – ' ttl{j}]); ylim(ax(j), [-20 20]);
end
scope_save(f, ax, [prefix 'cmp_steady.png']);

% 2) Pho song hai 100% tai
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1200 650]);
tl = tiledlayout(f, 2, 1, 'TileSpacing', 'compact', 'Padding', 'compact');
hh = 2:25;
lim = 4*(hh < 11) + 2*(hh >= 11 & hh < 17) + 1.5*(hh >= 17 & hh < 23) + 0.6*(hh >= 23 & hh < 35);
for j = 1:2
    ra = R.(pairs{j}{1}); rb = R.(pairs{j}{2});
    axj = nexttile(tl); scope_axes(axj);
    b = bar(axj, hh, [ra.full.Hd(hh); rb.full.Hd(hh)]', 'grouped');
    b(1).FaceColor = C.blue; b(2).FaceColor = C.green;
    stairs(axj, [hh - 0.5, hh(end) + 0.5], [lim, lim(end)], 'Color', C.red, 'LineWidth', 2);
    xlim(axj, [1.5 25.5]); ylim(axj, [0 5]);
    title(axj, ['Sóng hài dòng điện lưới, 100% tải (% dòng định mức) – ' ttl{j}]);
    legend(axj, sprintf('Liên tục, TDD = %.2f%%', ra.full.TDD), sprintf('Số, TDD = %.2f%%', rb.full.TDD), ...
           'Giới hạn IEEE 1547', 'Location', 'northeast', 'FontSize', 13);
end
xlabel(axj, 'Bậc sóng hài', 'FontSize', 15);
exportgraphics(f, fullfile('figures', [prefix 'cmp_spectrum.png']), 'Resolution', 150); close(f);

% 3) Nhay tai (luoi 220 V)
a = S.(pairI{1}); b = S.(pairI{2});
k = a.t >= t_up - 0.1 & a.t < t_down + 0.3;
kb = b.t >= t_up - 0.1 & b.t < t_down + 0.3;
[f, ax] = scope_fig(2, 620);
scope_line(ax(1), a.t(k), a.vdc(k), C.blue, {}, 2.5);
plot(ax(1), b.t(kb), b.vdc(kb), 'Color', C.green, 'LineWidth', 1.5);
ylim(ax(1), [Vdc - 30, Vdc + 30]);
legend(ax(1), {'u_{dc} liên tục', 'u_{dc} số'}, 'Location', 'northeast', 'FontSize', 13, 'AutoUpdate', 'off');
title(ax(1), 'Điện áp một chiều khi nhảy tải 50% → 100% → 50% (V)');
scope_line(ax(2), a.t(k), [a.Im(k) b.Im(kb)], [C.blue; C.green], {'I_m^* liên tục', 'I_m^* số'}, [2.5 1.5]);
title(ax(2), 'Biên độ dòng đặt (A)'); ylim(ax(2), [0 20]);
scope_save(f, ax, [prefix 'cmp_loadstep.png']);

% 4) Khoi dong (luoi 220 V)
k = a.t >= t_en - 0.02 & a.t < t_en + 0.1;
kb = b.t >= t_en - 0.02 & b.t < t_en + 0.1;
[f, ax] = scope_fig(2, 620);
scope_line(ax(1), a.t(k), [a.is(k) b.is(kb) a.ir(k)], [C.blue; C.green; C.gray], ...
           {'i_s liên tục', 'i_s số', 'i_s^*'}, [2.5 1.5 1.2]);
title(ax(1), 'Dòng điện lưới khi khởi động (A)'); ylim(ax(1), [-20 20]);
scope_line(ax(2), a.t(k), [a.vdc(k) b.vdc(kb)], [C.blue; C.green], {'u_{dc} liên tục', 'u_{dc} số'}, [2.5 1.5]);
title(ax(2), 'Điện áp một chiều (V)');
scope_save(f, ax, [prefix 'cmp_startup.png']);
end
