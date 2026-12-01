function [f, ax] = scope_fig(n, h)
%% TAO HINH n TRUC XEP CHONG KIEU SIMULINK SCOPE ("Print to Figure")
f = figure('Visible', 'off', 'Color', 'w', 'Position', [0 0 1200 h]);
tl = tiledlayout(f, n, 1, 'TileSpacing', 'compact', 'Padding', 'compact');
ax = gobjects(n, 1);
for j = 1:n
    ax(j) = nexttile(tl);
    scope_axes(ax(j));
end
linkaxes(ax, 'x');
end
