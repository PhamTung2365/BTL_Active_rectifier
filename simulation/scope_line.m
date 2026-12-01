function scope_line(ax, t, Y, colors, names, lw)
%% VE CAC TIN HIEU LEN MOT TRUC KIEU SCOPE; chu thich chi khi co tu 2 tin hieu
if numel(lw) == 1, lw = repmat(lw, 1, size(Y, 2)); end
for j = 1:size(Y, 2)
    plot(ax, t, Y(:, j), 'Color', colors(j, :), 'LineWidth', lw(j));
end
xlim(ax, [t(1) t(end)]);
% dat truoc gioi han truc tung theo du lieu (+10%) de hinh xuat ra luon co duong ve
lo = min(Y(:)); hi = max(Y(:)); pad = 0.1*max(hi - lo, 1);
ylim(ax, [lo - pad, hi + pad]);
if numel(names) > 1
    legend(ax, names, 'Location', 'northeast', 'FontSize', 13, 'Box', 'on', 'AutoUpdate', 'off');
end
end
