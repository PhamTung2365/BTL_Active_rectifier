%% PHO HAI DONG LUOI KHI LUOI CO HAI 3, 5, 7: PR + KHU HAI (slide "luoi co hai")
%  results_v9.mat: c_harm voi sw_hc = 1 (bo dieu khien thiet ke: PR + khu hai 3, 5, 7), 50% va 100% tai
%  Cung kieu pho slide xac lap: truc tuyen tinh, xanh la = 50% tai, xanh lam = 100% tai.
%  Chi ve bac 2..15 (nhom < 11 chua 3, 5, 7 va nhom 11-17 dau tien); bac cao hon deu < 0,25% va van tinh trong TDD.
%  Chay: matlab -batch "cd simulation; plot_hc"
here = fileparts(mfilename('fullpath')); cd(here);
B = load('results_v9.mat', 'R'); M = B.R.c_harm;
C = scope_colors();
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1100 480]);
ax = axes(f); hh = 2:15;
b = bar(ax, hh, [M.half.Hd(hh); M.full.Hd(hh)]', 'grouped'); hold(ax, 'on');
b(1).FaceColor = C.green; b(2).FaceColor = C.blue;
lim = 4*(hh < 11) + 2*(hh >= 11);
stairs(ax, [hh - 0.5, 15.5], [lim, lim(end)], 'Color', C.red, 'LineWidth', 2);
scope_axes(ax); xlim(ax, [1.5 15.5]); ylim(ax, [0 5]); xticks(ax, 2:15);
xlabel(ax, 'Bậc sóng hài', 'FontSize', 15); title(ax, 'Lưới có hài 3, 5, 7: sóng hài dòng điện lưới (% dòng định mức)');
legend(ax, sprintf('50%% tải, TDD = %.2f%%', M.half.TDD), sprintf('100%% tải, TDD = %.2f%%', M.full.TDD), ...
       'Giới hạn IEEE 1547', 'Location', 'north', 'NumColumns', 3, 'FontSize', 13);
exportgraphics(f, fullfile('figures', 'sim9c_hc_harm_spectrum.png'), 'Resolution', 150); close(f);
fprintf('Bac > 15: max 50%% = %.3f %%, max 100%% = %.3f %%\n', max(M.half.Hd(16:50)), max(M.full.Hd(16:50)));
