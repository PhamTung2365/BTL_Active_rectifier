%% PHO HAI DONG LUOI KHI LUOI CO HAI 3, 5, 7: CHI PR / PR + KHU HAI (slide "luoi co hai")
%  test_hc0_v9.mat: chay c_harm voi sw_hc = 0;  results_v9.mat: c_harm voi sw_hc = 1
%  Chay: matlab -batch "cd simulation; plot_hc"
here = fileparts(mfilename('fullpath')); cd(here);
A = load('test_hc0_v9.mat', 'M'); B = load('results_v9.mat', 'R');
hh = 2:25; a = A.M.full.Hd(hh); b = B.R.c_harm.full.Hd(hh);
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1100 480]);
bar(hh, [a; b]', 'grouped'); hold on;
lim = 4*(hh < 11) + 2*(hh >= 11 & hh < 17) + 1.5*(hh >= 17 & hh < 23) + 0.6*(hh >= 23);
stairs([hh - 0.5, 25.5], [lim, lim(end)], 'r', 'LineWidth', 1.5);
set(gca, 'YScale', 'log', 'FontSize', 13); ylim([0.01 30]); grid on; xlim([1.5 25.5]);
xlabel('Bậc sóng hài'); ylabel('% dòng định mức 12,86 A (log)');
legend(sprintf('Chỉ PR, TDD = %.2f%%', A.M.full.TDD), sprintf('PR + khử hài 3, 5, 7, TDD = %.2f%%', B.R.c_harm.full.TDD), 'Giới hạn IEEE 1547');
title('Lưới có hài bậc 3, 5, 7 – mạch lọc LCL, 100% tải');
exportgraphics(f, fullfile('figures', 'sim9c_hc_harm_spectrum.png'), 'Resolution', 150); close(f);
