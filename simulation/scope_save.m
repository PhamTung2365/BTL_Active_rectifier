function scope_save(f, ax, file)
%% GHI NHAN TRUC HOANH "Time" O TRUC CUOI, "Offset=0" GOC DUOI TRAI, XUAT PNG
for j = 1:numel(ax) - 1
    ax(j).XTickLabel = {};
end
xlabel(ax(end), 'Time', 'FontSize', 15);
annotation(f, 'textbox', [0.003 0.0 0.12 0.05], 'String', 'Offset=0', 'EdgeColor', 'none', ...
           'FontSize', 12, 'FontName', 'Helvetica', 'VerticalAlignment', 'bottom');
exportgraphics(f, fullfile('figures', file), 'Resolution', 150);
close(f);
end
