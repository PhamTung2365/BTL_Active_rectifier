function annotate_margins(f, fc, pm, f180, GMdb, fs)
% Ve PM (xanh) tai f_c va GM (do) tai f_180 len figure Bode 2 truc.
% Nhan dat o vung trong (GM: phia tren duong 0 dB, ben trai f_180; PM: duoi -180 deg, ben phai f_c), nen trang.
if nargin < 6, fs = 13; end
ax = findobj(f, 'Type', 'axes'); a2 = ax(1); a1 = ax(2);
red = [0.85 0 0]; grn = [0 0.55 0];
plot(a1, fc, 0, 'o', 'Color', grn, 'MarkerFaceColor', grn, 'MarkerSize', 8, 'HandleVisibility', 'off');
xline(a1, fc, ':', 'Color', grn, 'LineWidth', 1.4, 'HandleVisibility', 'off');
xline(a2, fc, ':', 'Color', grn, 'LineWidth', 1.4, 'HandleVisibility', 'off');
plot(a2, [fc fc], [-180, pm - 180], '-', 'Color', grn, 'LineWidth', 3.5, 'HandleVisibility', 'off');
text(a2, fc*1.15, -190, sprintf('PM = %.1f°\n(f_c = %.3g Hz)', pm, fc), 'Color', grn, ...
     'FontSize', fs, 'FontWeight', 'bold', 'VerticalAlignment', 'top', 'BackgroundColor', 'w', 'Margin', 1);
yline(a2, -180, '--', 'Color', [0.4 0.4 0.4], 'HandleVisibility', 'off');
if isfinite(GMdb)
  plot(a2, f180, -180, 'o', 'Color', red, 'MarkerFaceColor', red, 'MarkerSize', 8, 'HandleVisibility', 'off');
  xline(a1, f180, ':', 'Color', red, 'LineWidth', 1.4, 'HandleVisibility', 'off');
  xline(a2, f180, ':', 'Color', red, 'LineWidth', 1.4, 'HandleVisibility', 'off');
  plot(a1, [f180 f180], [-GMdb 0], '-', 'Color', red, 'LineWidth', 3.5, 'HandleVisibility', 'off');
  text(a1, f180/1.1, 4, sprintf('GM = %.1f dB\n(f = %.0f Hz)', GMdb, f180), 'Color', red, ...
       'FontSize', fs, 'FontWeight', 'bold', 'HorizontalAlignment', 'right', 'VerticalAlignment', 'bottom', ...
       'BackgroundColor', 'w', 'Margin', 1);
  ylim(a1, [min(-GMdb - 15, a1.YLim(1)), max(a1.YLim(2), 30)]);
end
yl = a2.YLim; ylim(a2, [min(yl(1), -260), max(yl(2), pm - 160)]);
