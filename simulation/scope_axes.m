function scope_axes(ax)
%% DINH DANG TRUC GIONG SIMULINK SCOPE: nen trang, luoi xam, khung kin, tieu de thuong
set(ax, 'Color', 'w', 'Box', 'on', 'FontName', 'Helvetica', 'FontSize', 15, ...
    'XGrid', 'on', 'YGrid', 'on', 'GridColor', [0.1 0.1 0.1], 'GridAlpha', 0.35, ...
    'XColor', [0.15 0.15 0.15], 'YColor', [0.15 0.15 0.15], 'LineWidth', 0.6, 'TickDir', 'in');
ax.Title.FontWeight = 'normal';
ax.Title.FontSize = 16;
hold(ax, 'on');
end
