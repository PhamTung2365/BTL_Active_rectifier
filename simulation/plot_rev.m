function plot_rev(name, s, t_rev, ttl)
%% VE KICH BAN NGHICH LUU KIEU SCOPE: u_dc, I_m*, dong/ap luoi truoc va sau khi doi dau dong tai DC
C = scope_colors();
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1200 1000]);
tl = tiledlayout(f, 4, 1, 'TileSpacing', 'compact', 'Padding', 'compact');
k = s.t >= t_rev - 0.2;
ax = nexttile(tl); scope_axes(ax); scope_line(ax, s.t(k), [s.vdc(k) s.vr(k)], [C.blue; C.red], {'u_{dc}', 'u_{dc}^*'}, [2 1.5]);
title(ax, sprintf('Điện áp một chiều (V) – %s: i_t 2,5 A \\rightarrow -5 A tại %.1f s', ttl, t_rev));
ax = nexttile(tl); scope_axes(ax); scope_line(ax, s.t(k), s.Im(k), C.green, {}, 2); title(ax, 'Biên độ dòng đặt I_m^* (A)');
k = s.t >= t_rev - 0.06 & s.t < t_rev;
ax = nexttile(tl); scope_axes(ax); scope_line(ax, s.t(k), [s.e(k)/20 s.is(k)], [C.red; C.blue], {'e_n/20', 'i_s'}, [1.5 2]);
title(ax, 'Trước khi đổi dấu: chỉnh lưu 50% tải (A)');
k = s.t >= s.t(end) - 0.06;
ax = nexttile(tl); scope_axes(ax); scope_line(ax, s.t(k), [s.e(k)/20 s.is(k)], [C.red; C.blue], {'e_n/20', 'i_s'}, [1.5 2]);
title(ax, 'Sau khi đổi dấu: nghịch lưu, trả 2 kW về lưới (A)'); xlabel(ax, 'Time');
exportgraphics(f, fullfile('figures', [name '.png']), 'Resolution', 150); close(f);
end
