function bode_draw(f, sys, w, names, ttl, cols, fs)
%% VE BODE (Hz) GIONG bodeplot CUA MATLAB: 2 truc bien do (dB) / pha (deg), luoi, chu thich
%  Dung bode() lay du lieu roi ve truc tiep (bodeplot khong hien net khi chay matlab -batch, figure an)
%  cols (tuy chon): mau tung duong, moi hang mot mau RGB
if nargin < 6 || isempty(cols), cols = [0 0.447 0.741; 0.85 0.325 0.098; 0.466 0.674 0.188]; end
if nargin < 7, fs = 15; end   % co chu truc (pt)
tl = tiledlayout(f, 2, 1, 'TileSpacing', 'compact', 'Padding', 'compact');
a1 = nexttile(tl); a2 = nexttile(tl);
M = []; P = [];
for j = 1:numel(sys)
    [m, p] = bode(sys{j}, w); m = 20*log10(squeeze(m)); p = squeeze(p);
    p = unwrap(p*pi/180)*180/pi; p = p - 360*round(p(1)/360);   % dua pha ve cung nhanh
    if j == 1, p1 = p; else, p = p - 360*round((p - p1)/360); end   % duong sau: cung nhanh voi duong dau (cong huong ly tuong lam unwrap nhay)
    semilogx(a1, w/2/pi, m, 'Color', cols(j, :), 'LineWidth', 2.4); hold(a1, 'on');
    semilogx(a2, w/2/pi, p, 'Color', cols(j, :), 'LineWidth', 2.4); hold(a2, 'on');
    M = [M; m(:)]; P = [P; p(:)]; %#ok<AGROW>
end
semilogx(a1, w([1 end])/2/pi, [0 0], 'k:', 'LineWidth', 0.8);
semilogx(a2, w([1 end])/2/pi, [-180 -180], 'k:', 'LineWidth', 0.8);
for a = [a1 a2]
    set(a, 'XScale', 'log', 'Box', 'on', 'XGrid', 'on', 'YGrid', 'on', 'XMinorGrid', 'on', 'FontSize', fs, 'LineWidth', 0.8);
    xlim(a, w([1 end])/2/pi);
end
ylim(a1, [max(min(M), -100) - 5, min(max(M), 120) + 5]);
ylim(a2, [max(floor(min(P)/45)*45, -360) - 10, ceil(max(P)/45)*45 + 10]);
ylabel(a1, 'Biên độ (dB)'); ylabel(a2, 'Pha (deg)'); xlabel(a2, 'Tần số (Hz)');
a1.XTickLabel = {};
title(a1, ttl, 'FontWeight', 'normal', 'FontSize', fs - 1);
legend(a1, names, 'Location', 'southwest', 'Interpreter', 'tex', 'FontSize', fs - 2);
end
