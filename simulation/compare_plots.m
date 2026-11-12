function compare_plots(prefix, S, R, pairI, pairH, lab)
%% HINH SO SANH CAU TRUC CO SO VA CAI TIEN (cung kich ban luoi)
%  Ve lai khong can mo phong:  load results_part4.mat; compare_plots('sim4_', S, R, {'base_ideal','imp_ideal'}, {'base_harm','imp_harm'})
run('params_sim.m');
% lab = {nhan A, nhan B, nhan A day du, nhan B day du}; mac dinh: cau truc co so / cai tien (Phan 4)
if nargin < 6
    lab = {'cơ sở', 'cải tiến', 'Cơ sở (T_{ov} = 25 ms)', 'Cải tiến (T_{ov} = 15 ms)'};
end
LA = [upper(lab{1}(1)) lab{1}(2:end)];  LB = [upper(lab{2}(1)) lab{2}(2:end)];
cb = [0.80 0.25 0.10]; ci = [0.00 0.35 0.65]; cg = [0.45 0.45 0.45];
set(0, 'DefaultAxesFontName', 'Arial', 'DefaultAxesFontSize', 10, 'DefaultLineLineWidth', 1);
pairs = {pairI, pairH}; ttl = {'Lưới lý tưởng', 'Lưới có hài bậc 3, 5, 7'};

% 1) Dong luoi xac lap 100% tai
f = figure('Visible', 'off', 'Position', [0 0 1100 650]);
tl = tiledlayout(f, 2, 1, 'TileSpacing', 'compact');
title(tl, ['Dòng lưới xác lập 100% tải: ' lab{1} ' và ' lab{2}], 'FontWeight', 'bold');
for j = 1:2
    a = S.(pairs{j}{1}); b = S.(pairs{j}{2}); ra = R.(pairs{j}{1}); rb = R.(pairs{j}{2});
    k = a.t >= t_down - 0.04 & a.t < t_down;
    nexttile; plot(a.t(k), a.e(k)/20, 'Color', cg); hold on;
    plot(a.t(k), a.is(k), 'Color', cb); plot(b.t(k), b.is(k), 'Color', ci);
    ylabel('A'); grid on; ylim([-20 20]);
    title(sprintf('%s – TDD: %s %.2f%%, %s %.2f%%', ttl{j}, lab{1}, ra.full.TDD, lab{2}, rb.full.TDD));
    legend('e_n / 20', ['i_s ' lab{1}], ['i_s ' lab{2}], 'Location', 'eastoutside');
end
xlabel('t (s)');
exportgraphics(f, fullfile('figures', [prefix 'cmp_steady.png']), 'Resolution', 200); close(f);

% 2) Pho song hai 100% tai
f = figure('Visible', 'off', 'Position', [0 0 1100 420]);
tl = tiledlayout(f, 1, 2, 'TileSpacing', 'compact');
title(tl, 'Phổ sóng hài dòng lưới (100% tải) so với giới hạn IEEE 1547', 'FontWeight', 'bold');
hh = 2:25;
lim = 4*(hh < 11) + 2*(hh >= 11 & hh < 17) + 1.5*(hh >= 17 & hh < 23) + 0.6*(hh >= 23 & hh < 35) + 0.3*(hh >= 35);
for j = 1:2
    ra = R.(pairs{j}{1}); rb = R.(pairs{j}{2});
    nexttile; b = bar(hh, [ra.full.Hd(hh); rb.full.Hd(hh)]', 'grouped'); hold on;
    b(1).FaceColor = cb; b(2).FaceColor = ci;
    stairs([hh - 0.5, hh(end) + 0.5], [lim, lim(end)], 'k', 'LineWidth', 1.5);
    xlabel('Bậc sóng hài h'); ylabel('% dòng định mức'); grid on; xlim([1.5 25.5]); ylim([0 6]);
    title(ttl{j});
    legend(sprintf('%s (TDD %.2f%%)', LA, ra.full.TDD), sprintf('%s (TDD %.2f%%)', LB, rb.full.TDD), ...
           'Giới hạn IEEE 1547', 'Location', 'northeast');
end
exportgraphics(f, fullfile('figures', [prefix 'cmp_spectrum.png']), 'Resolution', 200); close(f);

% 3) Nhay tai (luoi ly tuong)
a = S.(pairI{1}); b = S.(pairI{2}); ra = R.(pairI{1}); rb = R.(pairI{2});
f = figure('Visible', 'off', 'Position', [0 0 1100 420]);
tl = tiledlayout(f, 1, 2, 'TileSpacing', 'compact');
title(tl, ['Điện áp một chiều khi nhảy tải: ' lab{1} ' và ' lab{2}], 'FontWeight', 'bold');
t0s = [t_up t_down]; tt = {'Tải 50% \rightarrow 100%', 'Tải 100% \rightarrow 50%'};
for j = 1:2
    k = a.t >= t0s(j) - 0.05 & a.t < t0s(j) + 0.3;
    nexttile; plot(a.t(k), a.vdc(k), 'Color', cb); hold on; plot(b.t(k), b.vdc(k), 'Color', ci);
    yline(Vdc*[0.99 1.01], ':', 'Color', cg, 'HandleVisibility', 'off'); xline(t0s(j), '--k', 'HandleVisibility', 'off');
    ylabel('u_{dc} (V)'); xlabel('t (s)'); grid on; title(tt{j}); ylim([375 425]);
    if j == 1
        legend(sprintf('%s: sụt %.1f V, %.0f ms', lab{3}, -ra.sag, 1e3*ra.rec_up), ...
               sprintf('%s: sụt %.1f V, %.0f ms', lab{4}, -rb.sag, 1e3*rb.rec_up), 'Location', 'southeast');
    end
end
exportgraphics(f, fullfile('figures', [prefix 'cmp_loadstep.png']), 'Resolution', 200); close(f);

% 4) Khoi dong (luoi ly tuong)
f = figure('Visible', 'off', 'Position', [0 0 1100 420]);
tl = tiledlayout(f, 1, 2, 'TileSpacing', 'compact');
title(tl, ['Khởi động tại t = 0,1 s: ' lab{1} ' và ' lab{2} ' (lưới lý tưởng)'], 'FontWeight', 'bold');
k = a.t >= t_en - 0.01 & a.t < t_en + 0.06;
nexttile; plot(a.t(k), a.is(k), 'Color', cb); hold on; plot(b.t(k), b.is(k), 'Color', ci); plot(a.t(k), a.ir(k), '--', 'Color', cg);
ylabel('i_s (A)'); xlabel('t (s)'); grid on; xline(t_en, '--k', 'HandleVisibility', 'off'); ylim([-15 15]);
legend(['i_s ' lab{1}], ['i_s ' lab{2}], ['i_s^* ' lab{1}], 'Location', 'southwest'); title('Dòng lưới');
nexttile; plot(a.t(k), a.is(k) - a.ir(k), 'Color', cb); hold on; plot(b.t(k), b.is(k) - b.ir(k), 'Color', ci);
ylabel('i_s - i_s^* (A)'); xlabel('t (s)'); grid on; xline(t_en, '--k', 'HandleVisibility', 'off'); ylim([-10 10]);
legend(sprintf('%s (max %.1f A)', LA, ra.start_err), sprintf('%s (max %.1f A)', LB, rb.start_err), 'Location', 'southwest');
title('Sai lệch dòng');
exportgraphics(f, fullfile('figures', [prefix 'cmp_startup.png']), 'Resolution', 200); close(f);

% 5) u_dc do ve va sau Notch (cai tien, 100% tai)
k = b.t >= t_down - 0.04 & b.t < t_down;
f = figure('Visible', 'off', 'Position', [0 0 1100 350]);
plot(b.t(k), b.vdc(k), 'Color', cb); hold on; plot(b.t(k), b.vf(k), 'Color', ci, 'LineWidth', 1.5);
ylabel('u_{dc} (V)'); xlabel('t (s)'); grid on; legend('u_{dc} đo về', 'u_{dc,f} sau Notch 100 Hz', 'Location', 'eastoutside');
title('Tác dụng của bộ lọc Notch 100 Hz (100% tải)');
exportgraphics(f, fullfile('figures', [prefix 'notch_vdc.png']), 'Resolution', 200); close(f);
end
