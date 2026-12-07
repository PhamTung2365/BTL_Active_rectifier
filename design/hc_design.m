%% THU BO KHU HAI BAC 3, 5, 7 SONG SONG VOI PR (vong dong, mach loc LCL)
%  G_hc(s) = sum_h 2 K_ih w_ch s / (s^2 + 2 w_ch s + (h w1)^2)
%  Kiem tra roi rac chinh xac: (PR + HC) Tustin . z^-1 . ZOH(doi tuong LCL), quet K_ih va f_c
here = fileparts(mfilename('fullpath'));
run(fullfile(here, '..', 'simulation', 'params_sim.m'));
s = tf('s'); z = tf('z', Ts);
Zc = Rd + 1/(Cf*s);
G_lcl = minreal(Zc/((Li*s + rLi)*(Lg*s + rLg) + Zc*((Li*s + rLi) + (Lg*s + rLg))));
Gp = c2d(G_lcl, Ts, 'zoh')*z^-1;
H = [3 5 7];
for fc = [500 750]
    wc = 2*pi*fc;
    Gc = exp(-1j*wc*Td)/(1j*wc*L + rL);  Ac = 60 - (angle(Gc)*180/pi + 180);
    Kp = cosd(Ac)/abs(Gc);  Kr = tand(-Ac)*Kp*(wc^2 - w0^2)/wc;
    Gpr = (Kp*s^2 + (2*pi*Kp + Kr)*s + Kp*w0^2)/(s^2 + 2*pi*s + w0^2);
    for Kh = [0 25 50 100 200]
        for wch_mode = 1:2
            Ghc = 0;
            for h = H
                wch = pi*(wch_mode == 1) + h*pi*(wch_mode == 2);   % pi hoac h.pi (dai +-1 % tan so)
                Ghc = Ghc + 2*Kh*wch*s/(s^2 + 2*wch*s + (h*w0)^2);
            end
            Lz = c2d(Gpr + Ghc, Ts, 'tustin')*Gp;
            m = allmargin(Lz);
            p = max(abs(pole(feedback(Lz, 1))));
            % do loi vong ho tai cac bac hai -> he so suy giam nhieu e_h
            g = squeeze(abs(freqresp(Lz, H*w0)))';
            fprintf('fc = %3d, Kh = %3d, w_ch = %s: PMmin = %5.1f deg (fc = %s Hz), GMmin = %5.1f dB, max|p| = %.4f, |L(h)| = %s\n', ...
                fc, Kh, ternary(wch_mode == 1, 'pi  ', 'h.pi'), min([m.PhaseMargin inf]), mat2str(round(m.PMFrequency/2/pi)), ...
                20*log10(min([m.GainMargin inf])), p, mat2str(round(g, 1)));
            if Kh == 0, break; end
        end
    end
end
function r = ternary(c, a, b), if c, r = a; else, r = b; end, end
