function annotate_margins(f, fc, pm, f180, GMdb)
% Ve PM (xanh) tai f_c va GM (do) tai f_180 len figure Bode 2 truc
ax = findobj(f, 'Type', 'axes'); a2 = ax(1); a1 = ax(2);
red = [0.85 0 0]; grn = [0 0.55 0];
plot(a1, fc, 0, 'o', 'Color', grn, 'MarkerFaceColor', grn, 'MarkerSize', 7, 'HandleVisibility', 'off');
xline(a1, fc, ':', 'Color', grn, 'LineWidth', 1.2, 'HandleVisibility', 'off');
xline(a2, fc, ':', 'Color', grn, 'LineWidth', 1.2, 'HandleVisibility', 'off');
plot(a2, [fc fc], [-180, pm - 180], '-', 'Color', grn, 'LineWidth', 3, 'HandleVisibility', 'off');
text(a2, fc*1.12, -185, sprintf('PM = %.1f°\n(f_c = %.4g Hz)', pm, fc), 'Color', grn, ...
     'FontSize', 13, 'FontWeight', 'bold', 'VerticalAlignment', 'top');
yline(a2, -180, '--', 'Color', [0.4 0.4 0.4], 'HandleVisibility', 'off');
if isfinite(GMdb)
  plot(a2, f180, -180, 'o', 'Color', red, 'MarkerFaceColor', red, 'MarkerSize', 7, 'HandleVisibility', 'off');
  xline(a1, f180, ':', 'Color', red, 'LineWidth', 1.2, 'HandleVisibility', 'off');
  xline(a2, f180, ':', 'Color', red, 'LineWidth', 1.2, 'HandleVisibility', 'off');
  plot(a1, [f180 f180], [-GMdb 0], '-', 'Color', red, 'LineWidth', 3, 'HandleVisibility', 'off');
  text(a1, f180*1.15, -GMdb/2, sprintf('GM = %.1f dB\n(f = %.0f Hz)', GMdb, f180), 'Color', red, ...
       'FontSize', 13, 'FontWeight', 'bold');
  ylim(a1, [min(-GMdb - 15, a1.YLim(1)), max(a1.YLim(2), 10)]);
end
yl = a2.YLim; ylim(a2, [min(yl(1), -240), max(yl(2), pm - 160)]);
